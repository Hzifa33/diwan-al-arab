#!/usr/bin/env python3
"""
Diwan Al-Arab (ديوان العرب) — Multi-Format Open Arabic Poetry Export Pipeline.

Streams directly from the compact Arabic poetry SQLite corpus (`.db.xz`, `.db.gz`, or `.db`)
and produces developer-ready editions in all major open formats with bounded memory usage
(< 1.5 GB RAM) and full SHA-256 verification:

  1. SQLite Plain-Text Edition (`diwan-al-arab-plain.db.xz`) — Standard UTF-8 body & bio + FTS5
  2. SQLite Compact Edition (`diwan-al-arab-compact.db.xz`) — Lossless arabic1b raw blocks
  3. NDJSON / JSONL (`poems.jsonl.zst`, `poets.jsonl.gz`, `verses.jsonl.zst`, `feeling_verses.jsonl.gz`)
  4. Standard JSON by Literary Era (`poems-by-era-json.tar.zst`, `poets.json.gz`, `taxonomies.json`, `collections.json`, `featured_verses.json`)
  5. Apache Parquet (`poems.parquet`, `poets.parquet`, `verses.parquet`, `feeling_verses.parquet`) — Zstd columnar
  6. RFC-4180 CSV (`poems.csv.zst`, `poets.csv.gz`, `verses.csv.zst`, `feeling_verses.csv.gz`, `featured_verses.csv`)
  7. LLM / NLP Plain-Text Corpus (`corpus-plain-text.txt.zst`)
  8. Lightweight In-Repo Taxonomies (`data/taxonomies/*.json`) & Samples (`samples/*`)
  9. Machine-Readable Manifest (`manifest.json`), Croissant Metadata (`croissant.json`) & `SHA256SUMS.txt`
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import lzma
import re
import shutil
import sqlite3
import subprocess
import tarfile
import tempfile
import time
import zlib
from pathlib import Path
from typing import Any

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:
    pa = None  # type: ignore
    pq = None  # type: ignore

try:
    import zstandard as zstd
except ImportError:
    zstd = None  # type: ignore


# ── Lossless 1-byte Arabic Codec (`arabic1b`) ─────────────────────────────────

_UNPACK_MAP = [
    chr(i) if i < 0x7F else (chr(0x0600 + (i & 0x7F)) if i >= 0x80 else "")
    for i in range(256)
]


def unpack_arabic(data: bytes | memoryview) -> str:
    raw = bytes(data) if isinstance(data, memoryview) else data
    if not raw:
        return ""
    if 0x7F not in raw:
        umap = _UNPACK_MAP
        return "".join(umap[b] for b in raw)
    chars: list[str] = []
    umap = _UNPACK_MAP
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b != 0x7F:
            chars.append(umap[b])
            i += 1
        else:
            if i + 1 >= n:
                break
            ln = raw[i + 1]
            chars.append(raw[i + 2 : i + 2 + ln].decode("utf-8", "replace"))
            i += 2 + ln
    return "".join(chars)


def is_zlib_blob(blob: bytes) -> bool:
    if len(blob) < 2:
        return False
    cmf, flg = blob[0], blob[1]
    return (cmf & 0x0F) == 8 and ((cmf << 8) | flg) % 31 == 0


def decode_block(blob: bytes, is_raw: bool) -> bytes:
    if is_raw:
        return blob
    if is_zlib_blob(blob):
        try:
            return zlib.decompress(blob)
        except zlib.error:
            return blob
    return blob


def decode_bio(bio_z: bytes | None, bio_is_raw: bool = False) -> str:
    if not bio_z:
        return ""
    raw = bytes(bio_z)
    if not bio_is_raw and is_zlib_blob(raw):
        try:
            return unpack_arabic(zlib.decompress(raw))
        except zlib.error:
            pass
    return unpack_arabic(raw)


# ── Arabic Normalization (100% compatible with FTS5 index) ────────────────────

_DIACRITICS_RE = re.compile(
    r"[\u0610-\u061A\u061C\u064B-\u065F\u0670\u06D6-\u06ED\u0640"
    r"\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]"
)
_NON_ARABIC_RE = re.compile(r"[^\u0621-\u064A0-9\s]+")
_MULTI_SPACE_RE = re.compile(r"\s+")
_NORM_TRANS = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",
        "ى": "ي",
        "ی": "ي",
        "ة": "ه",
        "ک": "ك",
        "ﻵ": "لا",
        "ﻶ": "لا",
        "ﻷ": "لا",
        "ﻸ": "لا",
        "ﻹ": "لا",
        "ﻺ": "لا",
        "ﻻ": "لا",
        "ﻼ": "لا",
    }
)


def normalize_arabic(text: str) -> str:
    if not text:
        return ""
    s = _DIACRITICS_RE.sub("", text)
    s = s.translate(_NORM_TRANS)
    s = _NON_ARABIC_RE.sub(" ", s)
    return _MULTI_SPACE_RE.sub(" ", s).strip()


def parse_verses(body: str) -> list[dict[str, str]]:
    """Parses canonical tab/newline poem body into list of {sadr, ajuz}."""
    if not body:
        return []
    verses: list[dict[str, str]] = []
    for line in body.split("\n"):
        if not line.strip():
            continue
        if "\t" in line:
            left, right = line.split("\t", 1)
            verses.append({"sadr": left.strip(), "ajuz": right.strip()})
        else:
            verses.append({"sadr": line.strip(), "ajuz": ""})
    return verses


# ── Compression Helpers ───────────────────────────────────────────────────────


class ZstdTextWriter:
    """Streaming UTF-8 text writer backed by zstandard or CLI `zstd`."""

    def __init__(self, path: Path, level: int = 10) -> None:
        self.path = path
        self.level = level
        self._fh = None
        self._cctx = None
        self._stream = None
        self._text = None
        self._proc = None

    def __enter__(self) -> io.TextIOWrapper:
        if zstd is not None:
            self._fh = open(self.path, "wb")
            self._cctx = zstd.ZstdCompressor(level=self.level, threads=-1)
            self._stream = self._cctx.stream_writer(self._fh, closefd=False)
            self._text = io.TextIOWrapper(self._stream, encoding="utf-8", newline="")
            return self._text
        self._proc = subprocess.Popen(
            ["zstd", f"-{self.level}", "-T0", "-q", "-f", "-o", str(self.path)],
            stdin=subprocess.PIPE,
        )
        assert self._proc.stdin is not None
        self._text = io.TextIOWrapper(self._proc.stdin, encoding="utf-8", newline="")
        return self._text

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._text is not None:
            try:
                self._text.flush()
                self._text.close()
            except ValueError:
                pass
        if self._stream is not None:
            try:
                if not getattr(self._stream, "closed", False):
                    self._stream.close()
            except ValueError:
                pass
        if self._fh is not None:
            try:
                if not self._fh.closed:
                    self._fh.close()
            except ValueError:
                pass
        if self._proc is not None:
            rc = self._proc.wait()
            if rc != 0 and exc_type is None:
                raise RuntimeError(f"zstd exited with code {rc} for {self.path}")


def compress_xz(src: Path, dst: Path, preset: int = 6) -> None:
    """Uses multi-threaded `xz -T0` if available, else Python lzma."""
    if shutil.which("xz"):
        with open(dst, "wb") as fout:
            subprocess.run(
                ["xz", f"-{preset}", "-T0", "-c", str(src)],
                stdout=fout,
                check=True,
            )
        return
    with open(src, "rb") as fin, lzma.open(
        dst, "wb", format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=preset
    ) as fout:
        shutil.copyfileobj(fin, fout, length=4 * 1024 * 1024)


def decompress_source(src: Path, dst: Path) -> None:
    suffix = src.suffix.lower()
    if suffix in {".db", ".sqlite"}:
        shutil.copyfile(src, dst)
    elif suffix == ".xz":
        if shutil.which("xz"):
            with open(dst, "wb") as fout:
                subprocess.run(["xz", "-dc", "-T0", str(src)], stdout=fout, check=True)
        else:
            with lzma.open(src, "rb") as fin, open(dst, "wb") as fout:
                shutil.copyfileobj(fin, fout, length=4 * 1024 * 1024)
    elif suffix == ".gz":
        with gzip.open(src, "rb") as fin, open(dst, "wb") as fout:
            shutil.copyfileobj(fin, fout, length=4 * 1024 * 1024)
    else:
        raise ValueError(f"Unsupported input extension: {src}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def build_croissant_metadata(manifest: dict[str, Any], repo_slug: str, release_tag: str) -> dict[str, Any]:
    """Builds MLCommons Croissant 1.0 JSON-LD dataset metadata for research & ML platforms."""
    repo_url = f"https://github.com/{repo_slug}"
    counts = manifest["counts"]
    distribution: list[dict[str, Any]] = []
    mime_map = {
        ".parquet": "application/vnd.apache.parquet",
        ".zst": "application/zstd",
        ".gz": "application/gzip",
        ".xz": "application/x-xz",
        ".json": "application/json",
        ".csv": "text/csv",
    }
    for asset in manifest["assets"]:
        ext = Path(asset["name"]).suffix.lower()
        distribution.append(
            {
                "@type": "cr:FileObject",
                "@id": asset["name"],
                "name": asset["name"],
                "contentUrl": asset["download_url"],
                "contentSize": f"{asset['size_bytes']} B",
                "encodingFormat": mime_map.get(ext, "application/octet-stream"),
                "sha256": asset["sha256"],
            }
        )
    return {
        "@context": {
            "@language": "ar",
            "@vocab": "https://schema.org/",
            "cr": "http://mlcommons.org/croissant/",
            "sc": "https://schema.org/",
        },
        "@type": "sc:Dataset",
        "name": "Diwan Al-Arab — ديوان العرب (Open Arabic Poetry Corpus)",
        "alternateName": ["Diwan Al-Arab", "ديوان العرب", "Open Arabic Poetry Dataset"],
        "description": (
            f"The largest open-source Arabic poetry corpus: {counts['verses']:,} verses, "
            f"{counts['poems']:,} poems, and {counts['poets']:,} poets across {counts['eras']} literary eras, "
            f"{counts['meters']} prosodic meters, {counts['rhymes']} rhymes, {counts['themes']} themes, "
            f"{counts['collections']} literary anthologies, and a {counts['feelings']}-emotion atlas."
        ),
        "version": release_tag,
        "license": "https://opensource.org/licenses/MIT",
        "url": repo_url,
        "inLanguage": ["ar"],
        "keywords": [
            "Arabic Poetry",
            "Arabic NLP",
            "Arabic Corpus",
            "Classical Arabic",
            "Arabic Prosody",
            "Arud",
            "Diwan Al-Arab",
            "ديوان العرب",
            "الشعر العربي",
        ],
        "creator": {
            "@type": "sc:Person",
            "name": "Hzifa33",
            "url": "https://hzifa33.com",
        },
        "datePublished": manifest["generated_at_utc"][:10],
        "distribution": distribution,
    }


# ── Main Export Engine ────────────────────────────────────────────────────────


def export_all(
    input_path: Path,
    dist_dir: Path,
    repo_root: Path,
    release_tag: str,
    repo_slug: str,
    skip_plain_sqlite: bool = False,
    sample_limit: int = 100,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    dist_dir.mkdir(parents=True, exist_ok=True)
    tax_dir = repo_root / "data" / "taxonomies"
    samples_dir = repo_root / "samples"
    tax_dir.mkdir(parents=True, exist_ok=True)
    samples_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="diwan_export_") as tmp:
        tmp_dir = Path(tmp)
        src_db_path = tmp_dir / "source.db"

        print(f"[1/8] Preparing source SQLite from {input_path.name}...", flush=True)
        decompress_source(input_path, src_db_path)
        print(
            f"      Uncompressed source DB: {src_db_path.stat().st_size / 1048576:.1f} MB "
            f"({time.perf_counter() - t0:.1f}s)",
            flush=True,
        )

        # Clean standalone metadata inside compact DB before compressing as diwan-al-arab-compact.db.xz
        compact_work_db = tmp_dir / "diwan_compact.db"
        shutil.copyfile(src_db_path, compact_work_db)
        ccon = sqlite3.connect(str(compact_work_db))
        ccon.executemany(
            "INSERT OR REPLACE INTO metadata(key, value) VALUES (?,?)",
            [
                ("project", "diwan-al-arab"),
                ("edition", "diwan_al_arab_compact_arabic1b"),
                ("release_tag", release_tag),
                ("dataset_repository", f"https://github.com/{repo_slug}"),
                ("format", "diwan_al_arab_compact_v2"),
            ],
        )
        ccon.commit()
        ccon.close()

        compact_dst = dist_dir / "diwan-al-arab-compact.db.xz"
        compress_xz(compact_work_db, compact_dst, preset=6)
        compact_work_db.unlink(missing_ok=True)

        con = sqlite3.connect(f"file:{src_db_path}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row

        tables_present = {
            r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        meta = {
            r["key"]: r["value"]
            for r in con.execute("SELECT key, value FROM metadata").fetchall()
        }
        blocks_are_raw = meta.get("content_blocks_codec") == "raw"
        bio_is_raw = meta.get("bio_codec") == "raw"

        # ── Step 2: Load & Export Taxonomies ──────────────────────────────────
        print("[2/8] Exporting taxonomies, anthologies, feelings & featured verses...", flush=True)
        eras = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, display_order, poet_count, poem_count "
                "FROM eras ORDER BY display_order"
            )
        ]
        meters = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, poem_count FROM meters ORDER BY poem_count DESC, id ASC"
            )
        ]
        themes = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, poem_count FROM themes ORDER BY poem_count DESC, id ASC"
            )
        ]
        rhymes = [
            dict(r)
            for r in con.execute(
                "SELECT id, name, letter, poem_count FROM rhymes ORDER BY poem_count DESC, id ASC"
            )
        ]
        poem_types = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, poem_count FROM poem_types ORDER BY poem_count DESC, id ASC"
            )
        ]
        collections = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, poem_count FROM collections ORDER BY id ASC"
            )
        ]
        feelings = [
            dict(r)
            for r in con.execute(
                "SELECT id, slug, name, wheel_term, parent_slug, verse_count "
                "FROM feelings ORDER BY id ASC"
            )
        ]
        featured_verses = [
            dict(r)
            for r in con.execute(
                "SELECT id, poem_id, poet_id, era_id, verse_index, verse_count, "
                "sadr, ajuz, poet_name, era_name, category, tag "
                "FROM featured_verses ORDER BY id ASC"
            )
        ]
        collection_poems = [
            dict(r)
            for r in con.execute(
                "SELECT collection_id, poem_id FROM collection_poems ORDER BY collection_id, poem_id"
            )
        ]

        feeling_verses_raw: list[tuple[int, int, int, int]] = []
        feeling_links_by_poem: dict[int, list[tuple[int, int, int]]] = {}
        if "feeling_verses" in tables_present:
            for fid, pid, vidx, rscore in con.execute(
                "SELECT feeling_id, poem_id, verse_index, rank_score "
                "FROM feeling_verses ORDER BY feeling_id ASC, rank_score DESC, poem_id ASC"
            ):
                feeling_verses_raw.append((int(fid), int(pid), int(vidx), int(rscore)))
                feeling_links_by_poem.setdefault(int(pid), []).append((int(fid), int(vidx), int(rscore)))

        era_map = {e["id"]: e for e in eras}
        meter_map = {m["id"]: m for m in meters}
        theme_map = {t["id"]: t for t in themes}
        rhyme_map = {r["id"]: r for r in rhymes}
        ptype_map = {pt["id"]: pt for pt in poem_types}
        feeling_map = {fl["id"]: fl for fl in feelings}

        # Write individual in-repo taxonomy JSONs
        for name, data in [
            ("eras", eras),
            ("meters", meters),
            ("themes", themes),
            ("rhymes", rhymes),
            ("poem_types", poem_types),
            ("collections", collections),
            ("collection_poems", collection_poems),
            ("feelings", feelings),
            ("featured_verses", featured_verses),
        ]:
            (tax_dir / f"{name}.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

        # Write dist/featured_verses.json & dist/featured_verses.csv
        (dist_dir / "featured_verses.json").write_text(
            json.dumps(featured_verses, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        with open(dist_dir / "featured_verses.csv", "w", encoding="utf-8", newline="") as f:
            if featured_verses:
                w = csv.DictWriter(f, fieldnames=list(featured_verses[0].keys()))
                w.writeheader()
                w.writerows(featured_verses)

        # ── Step 3: Export Poets (JSONL, JSON, CSV, Parquet) ──────────────────
        print("[3/8] Decoding & exporting poets...", flush=True)
        poets: list[dict[str, Any]] = []
        poet_name_map: dict[int, str] = {}

        for r in con.execute(
            "SELECT id, slug, era_id, name, name_vocalized, name_norm, nickname, "
            "dates_hijri, dates_gregorian, poem_count, verse_count, bio_z "
            "FROM poets ORDER BY id ASC"
        ):
            bio = decode_bio(r["bio_z"], bio_is_raw=bio_is_raw)
            era = era_map.get(r["era_id"], {})
            poet = {
                "id": r["id"],
                "slug": r["slug"],
                "era_id": r["era_id"],
                "era_name": era.get("name", ""),
                "name": r["name"],
                "name_vocalized": r["name_vocalized"],
                "name_norm": r["name_norm"],
                "nickname": r["nickname"],
                "dates_hijri": r["dates_hijri"],
                "dates_gregorian": r["dates_gregorian"],
                "poem_count": r["poem_count"],
                "verse_count": r["verse_count"],
                "bio": bio,
            }
            poets.append(poet)
            poet_name_map[r["id"]] = r["name"]

        with gzip.open(dist_dir / "poets.jsonl.gz", "wt", encoding="utf-8", compresslevel=6) as f:
            for p in poets:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        with gzip.open(dist_dir / "poets.json.gz", "wt", encoding="utf-8", compresslevel=6) as f:
            json.dump(poets, f, ensure_ascii=False)

        poet_csv_fields = list(poets[0].keys())
        with gzip.open(dist_dir / "poets.csv.gz", "wt", encoding="utf-8", newline="", compresslevel=6) as f:
            w = csv.DictWriter(f, fieldnames=poet_csv_fields)
            w.writeheader()
            w.writerows(poets)

        if pa is not None and pq is not None:
            poets_table = pa.Table.from_pylist(poets)
            pq.write_table(
                poets_table,
                dist_dir / "poets.parquet",
                compression="zstd",
                compression_level=9,
            )

        # Sample top 50 poets (by poem_count) into repo samples/
        top_poets = sorted(poets, key=lambda x: x["poem_count"], reverse=True)[:50]
        (samples_dir / "poets_sample.json").write_text(
            json.dumps(top_poets, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        # ── Step 4: Initialize Plain-Text Developer SQLite DB ─────────────────
        plain_db_path = tmp_dir / "diwan_al_arab_plain.db"
        plain_con: sqlite3.Connection | None = None
        if not skip_plain_sqlite:
            print("[4/8] Initializing plain-text developer SQLite schema...", flush=True)
            plain_con = sqlite3.connect(str(plain_db_path))
            plain_con.execute("PRAGMA page_size = 8192")
            plain_con.execute("PRAGMA journal_mode = OFF")
            plain_con.execute("PRAGMA synchronous = OFF")
            plain_con.execute("PRAGMA temp_store = MEMORY")
            plain_con.execute("PRAGMA cache_size = -131072")

            schema_sql = (repo_root / "schemas" / "sqlite_plain.sql").read_text(encoding="utf-8")
            plain_con.executescript(schema_sql)

            plain_con.executemany(
                "INSERT INTO eras VALUES (?,?,?,?,?,?)",
                [(e["id"], e["slug"], e["name"], e["display_order"], e["poet_count"], e["poem_count"]) for e in eras],
            )
            plain_con.executemany(
                "INSERT INTO meters VALUES (?,?,?,?)",
                [(m["id"], m["slug"], m["name"], m["poem_count"]) for m in meters],
            )
            plain_con.executemany(
                "INSERT INTO themes VALUES (?,?,?,?)",
                [(t["id"], t["slug"], t["name"], t["poem_count"]) for t in themes],
            )
            plain_con.executemany(
                "INSERT INTO rhymes VALUES (?,?,?,?)",
                [(r["id"], r["name"], r["letter"], r["poem_count"]) for r in rhymes],
            )
            plain_con.executemany(
                "INSERT INTO poem_types VALUES (?,?,?,?)",
                [(pt["id"], pt["slug"], pt["name"], pt["poem_count"]) for pt in poem_types],
            )
            plain_con.executemany(
                "INSERT INTO collections VALUES (?,?,?,?)",
                [(c["id"], c["slug"], c["name"], c["poem_count"]) for c in collections],
            )
            plain_con.executemany(
                "INSERT INTO feelings VALUES (?,?,?,?,?,?)",
                [(fl["id"], fl["slug"], fl["name"], fl["wheel_term"], fl["parent_slug"], fl["verse_count"]) for fl in feelings],
            )
            plain_con.executemany(
                "INSERT INTO poets VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                [
                    (
                        p["id"],
                        p["slug"],
                        p["era_id"],
                        p["name"],
                        p["name_vocalized"],
                        p["name_norm"],
                        p["nickname"],
                        p["dates_hijri"],
                        p["dates_gregorian"],
                        p["poem_count"],
                        p["verse_count"],
                        p["bio"],
                    )
                    for p in poets
                ],
            )
            plain_con.commit()

        # ── Step 5: Single-Pass Streaming Export of All Poems & Verses ────────
        print("[5/8] Streaming all poems & verses into all open formats...", flush=True)

        poems_by_block: dict[int, list[tuple]] = {}
        total_poems_expected = 0
        for row in con.execute(
            "SELECT id, slug, poet_id, era_id, meter_id, theme_id, rhyme_id, "
            "poem_type_id, meter_note, title, title_norm, verse_count, "
            "has_diacritics, is_free_verse, block_id, offset, length "
            "FROM poems ORDER BY block_id ASC, id ASC"
        ):
            poems_by_block.setdefault(row[14], []).append(tuple(row))
            total_poems_expected += 1

        collection_poem_ids = {cp["poem_id"] for cp in collection_poems}
        collection_poem_summary: dict[int, dict[str, Any]] = {}
        feeling_verses_enriched: list[dict[str, Any]] = []

        era_json_dir = tmp_dir / "poems_by_era"
        era_json_dir.mkdir(parents=True, exist_ok=True)
        era_files: dict[int, tuple[Path, io.TextIOWrapper, bool]] = {}
        for e in eras:
            ef_path = era_json_dir / f"{e['display_order']:02d}_{e['slug']}.json"
            ef_fh = open(ef_path, "w", encoding="utf-8")
            ef_fh.write("[\n")
            era_files[e["id"]] = (ef_path, ef_fh, True)

        poems_pq_writer = None
        verses_pq_writer = None
        poems_pa_schema = None
        verses_pa_schema = None
        if pa is not None and pq is not None:
            poems_pa_schema = pa.schema(
                [
                    ("id", pa.int32()),
                    ("slug", pa.string()),
                    ("title", pa.string()),
                    ("title_norm", pa.string()),
                    ("poet_id", pa.int32()),
                    ("poet_name", pa.string()),
                    ("era_id", pa.int16()),
                    ("era_name", pa.string()),
                    ("meter_id", pa.int16()),
                    ("meter_name", pa.string()),
                    ("theme_id", pa.int16()),
                    ("theme_name", pa.string()),
                    ("rhyme_id", pa.int16()),
                    ("rhyme_name", pa.string()),
                    ("rhyme_letter", pa.string()),
                    ("poem_type_id", pa.int16()),
                    ("poem_type_name", pa.string()),
                    ("meter_note", pa.string()),
                    ("verse_count", pa.int32()),
                    ("has_diacritics", pa.bool_()),
                    ("is_free_verse", pa.bool_()),
                    ("body", pa.string()),
                ]
            )
            verses_pa_schema = pa.schema(
                [
                    ("poem_id", pa.int32()),
                    ("poet_id", pa.int32()),
                    ("era_id", pa.int16()),
                    ("meter_id", pa.int16()),
                    ("verse_index", pa.int32()),
                    ("sadr", pa.string()),
                    ("ajuz", pa.string()),
                ]
            )
            poems_pq_writer = pq.ParquetWriter(
                dist_dir / "poems.parquet",
                poems_pa_schema,
                compression="zstd",
                compression_level=9,
            )
            verses_pq_writer = pq.ParquetWriter(
                dist_dir / "verses.parquet",
                verses_pa_schema,
                compression="zstd",
                compression_level=9,
            )

        poem_batch_sql: list[tuple] = []
        fts_batch_sql: list[tuple] = []
        poem_batch_pa: list[dict[str, Any]] = []
        verse_batch_pa: list[dict[str, Any]] = []
        sample_poems: list[dict[str, Any]] = []
        sample_verses: list[dict[str, Any]] = []
        sample_eras_seen: dict[int, int] = {}

        poems_exported = 0
        verses_exported = 0
        total_blocks = con.execute("SELECT COUNT(*) FROM content_blocks").fetchone()[0]

        poem_csv_cols = [
            "id", "slug", "title", "poet_id", "poet_name", "era_id", "era_name",
            "meter_id", "meter_name", "theme_id", "theme_name", "rhyme_id",
            "rhyme_letter", "poem_type_name", "verse_count", "has_diacritics",
            "is_free_verse", "body",
        ]
        verse_csv_cols = [
            "poem_id", "poet_id", "era_id", "meter_id", "verse_index", "sadr", "ajuz"
        ]

        with (
            ZstdTextWriter(dist_dir / "poems.jsonl.zst", level=9) as f_poems_jsonl,
            ZstdTextWriter(dist_dir / "verses.jsonl.zst", level=9) as f_verses_jsonl,
            ZstdTextWriter(dist_dir / "poems.csv.zst", level=9) as f_poems_csv,
            ZstdTextWriter(dist_dir / "verses.csv.zst", level=9) as f_verses_csv,
            ZstdTextWriter(dist_dir / "corpus-plain-text.txt.zst", level=9) as f_plain_txt,
        ):
            w_poems_csv = csv.writer(f_poems_csv)
            w_poems_csv.writerow(poem_csv_cols)
            w_verses_csv = csv.writer(f_verses_csv)
            w_verses_csv.writerow(verse_csv_cols)

            if plain_con is not None:
                plain_con.execute("BEGIN")

            for b_idx, (bid, blob) in enumerate(
                con.execute("SELECT id, data FROM content_blocks ORDER BY id ASC"), 1
            ):
                plist = poems_by_block.get(bid)
                if not plist:
                    continue
                block_bytes = decode_block(bytes(blob), is_raw=blocks_are_raw)

                for row in plist:
                    (
                        pid, slug, poet_id, era_id, meter_id, theme_id, rhyme_id,
                        poem_type_id, meter_note, title, title_norm, verse_count,
                        has_diacritics, is_free_verse, _bid, offset, length,
                    ) = row

                    body = unpack_arabic(block_bytes[offset : offset + length])
                    verses = parse_verses(body)
                    actual_vcount = len(verses) if verses else verse_count
                    poet_name = poet_name_map.get(poet_id, "")
                    era_name = era_map.get(era_id, {}).get("name", "")
                    meter_name = meter_map.get(meter_id, {}).get("name", "")
                    theme_name = theme_map.get(theme_id, {}).get("name", "") if theme_id else ""
                    rhyme_obj = rhyme_map.get(rhyme_id, {})
                    rhyme_name = rhyme_obj.get("name", "")
                    rhyme_letter = rhyme_obj.get("letter", "")
                    ptype_name = ptype_map.get(poem_type_id, {}).get("name", "") if poem_type_id else ""

                    if pid in collection_poem_ids:
                        collection_poem_summary[pid] = {
                            "poem_id": pid,
                            "slug": slug,
                            "title": title,
                            "poet_id": poet_id,
                            "poet_name": poet_name,
                            "era_name": era_name,
                            "meter_name": meter_name,
                            "rhyme_letter": rhyme_letter,
                            "verse_count": actual_vcount,
                        }

                    flinks = feeling_links_by_poem.get(pid)
                    if flinks:
                        for fid, vidx, rscore in flinks:
                            fl = feeling_map.get(fid, {})
                            v_hit = verses[vidx] if 0 <= vidx < len(verses) else (verses[0] if verses else {"sadr": title, "ajuz": ""})
                            feeling_verses_enriched.append(
                                {
                                    "feeling_id": fid,
                                    "feeling_slug": fl.get("slug", ""),
                                    "feeling_name": fl.get("name", ""),
                                    "poem_id": pid,
                                    "poet_id": poet_id,
                                    "poet_name": poet_name,
                                    "era_name": era_name,
                                    "verse_index": vidx,
                                    "rank_score": rscore,
                                    "sadr": v_hit["sadr"],
                                    "ajuz": v_hit["ajuz"],
                                }
                            )

                    poem_obj = {
                        "id": pid,
                        "slug": slug,
                        "title": title,
                        "title_norm": title_norm,
                        "poet_id": poet_id,
                        "poet_name": poet_name,
                        "era_id": era_id,
                        "era_name": era_name,
                        "meter_id": meter_id,
                        "meter_name": meter_name,
                        "theme_id": theme_id,
                        "theme_name": theme_name,
                        "rhyme_id": rhyme_id,
                        "rhyme_name": rhyme_name,
                        "rhyme_letter": rhyme_letter,
                        "poem_type_id": poem_type_id,
                        "poem_type_name": ptype_name,
                        "meter_note": meter_note,
                        "verse_count": actual_vcount,
                        "has_diacritics": bool(has_diacritics),
                        "is_free_verse": bool(is_free_verse),
                        "verses": verses,
                    }
                    poem_json_str = json.dumps(poem_obj, ensure_ascii=False)

                    # 1. Poems JSONL
                    f_poems_jsonl.write(poem_json_str + "\n")

                    # 2. Era-partitioned JSON array
                    ef_entry = era_files.get(era_id)
                    if ef_entry is not None:
                        ef_path, ef_fh, is_first = ef_entry
                        if not is_first:
                            ef_fh.write(",\n")
                        else:
                            era_files[era_id] = (ef_path, ef_fh, False)
                        ef_fh.write(poem_json_str)

                    # 3. Poems CSV
                    w_poems_csv.writerow(
                        [
                            pid, slug, title, poet_id, poet_name, era_id, era_name,
                            meter_id, meter_name, theme_id or "", theme_name, rhyme_id,
                            rhyme_letter, ptype_name, actual_vcount, int(bool(has_diacritics)),
                            int(bool(is_free_verse)), body,
                        ]
                    )

                    # 4. Plain-text LLM corpus
                    f_plain_txt.write(
                        f"=== {title} | {poet_name} | {era_name} | {meter_name} ===\n"
                    )
                    for v_idx, v in enumerate(verses):
                        sadr, ajuz = v["sadr"], v["ajuz"]
                        if ajuz:
                            f_plain_txt.write(f"{sadr} *** {ajuz}\n")
                        else:
                            f_plain_txt.write(f"{sadr}\n")

                        f_verses_jsonl.write(
                            json.dumps(
                                {
                                    "poem_id": pid,
                                    "poet_id": poet_id,
                                    "era_id": era_id,
                                    "meter_id": meter_id,
                                    "verse_index": v_idx,
                                    "sadr": sadr,
                                    "ajuz": ajuz,
                                },
                                ensure_ascii=False,
                            )
                            + "\n"
                        )
                        w_verses_csv.writerow(
                            [pid, poet_id, era_id, meter_id, v_idx, sadr, ajuz]
                        )
                        if verses_pq_writer is not None:
                            verse_batch_pa.append(
                                {
                                    "poem_id": pid,
                                    "poet_id": poet_id,
                                    "era_id": era_id,
                                    "meter_id": meter_id,
                                    "verse_index": v_idx,
                                    "sadr": sadr,
                                    "ajuz": ajuz,
                                }
                            )
                        verses_exported += 1
                    f_plain_txt.write("\n")

                    # 5. Parquet poem row
                    if poems_pq_writer is not None:
                        poem_batch_pa.append(
                            {
                                "id": pid,
                                "slug": slug,
                                "title": title,
                                "title_norm": title_norm,
                                "poet_id": poet_id,
                                "poet_name": poet_name,
                                "era_id": era_id,
                                "era_name": era_name,
                                "meter_id": meter_id,
                                "meter_name": meter_name,
                                "theme_id": theme_id,
                                "theme_name": theme_name,
                                "rhyme_id": rhyme_id,
                                "rhyme_name": rhyme_name,
                                "rhyme_letter": rhyme_letter,
                                "poem_type_id": poem_type_id,
                                "poem_type_name": ptype_name,
                                "meter_note": meter_note,
                                "verse_count": actual_vcount,
                                "has_diacritics": bool(has_diacritics),
                                "is_free_verse": bool(is_free_verse),
                                "body": body,
                            }
                        )

                    # 6. Plain SQLite batch
                    if plain_con is not None:
                        poem_batch_sql.append(
                            (
                                pid, slug, poet_id, era_id, meter_id, theme_id,
                                rhyme_id, poem_type_id, meter_note, title,
                                title_norm, actual_vcount, int(bool(has_diacritics)),
                                int(bool(is_free_verse)), body,
                            )
                        )
                        fts_batch_sql.append((pid, normalize_arabic(f"{title} {body}")))

                    # 7. Curated diverse in-repo sample (balanced across eras, vocalized preferred)
                    if (
                        len(sample_poems) < sample_limit
                        and sample_eras_seen.get(era_id, 0) < max(8, sample_limit // 10)
                        and 4 <= len(verses) <= 30
                        and has_diacritics
                    ):
                        sample_eras_seen[era_id] = sample_eras_seen.get(era_id, 0) + 1
                        sample_poems.append(poem_obj)
                        for v_idx, v in enumerate(verses):
                            if len(sample_verses) < 500:
                                sample_verses.append(
                                    {
                                        "poem_id": pid,
                                        "poet_id": poet_id,
                                        "poet_name": poet_name,
                                        "era_name": era_name,
                                        "verse_index": v_idx,
                                        "sadr": v["sadr"],
                                        "ajuz": v["ajuz"],
                                    }
                                )

                    poems_exported += 1

                if plain_con is not None and len(poem_batch_sql) >= 2500:
                    plain_con.executemany(
                        "INSERT INTO poems VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        poem_batch_sql,
                    )
                    plain_con.executemany(
                        "INSERT INTO poems_body_fts(rowid, body_norm) VALUES (?,?)",
                        fts_batch_sql,
                    )
                    poem_batch_sql.clear()
                    fts_batch_sql.clear()

                if poems_pq_writer is not None and len(poem_batch_pa) >= 25000:
                    poems_pq_writer.write_table(
                        pa.Table.from_pylist(poem_batch_pa, schema=poems_pa_schema)
                    )
                    poem_batch_pa.clear()

                if verses_pq_writer is not None and len(verse_batch_pa) >= 200000:
                    verses_pq_writer.write_table(
                        pa.Table.from_pylist(verse_batch_pa, schema=verses_pa_schema)
                    )
                    verse_batch_pa.clear()

                if b_idx % 400 == 0 or b_idx == total_blocks:
                    print(
                        f"      Block {b_idx:,}/{total_blocks:,} | "
                        f"{poems_exported:,}/{total_poems_expected:,} poems | "
                        f"{verses_exported:,} verses ({time.perf_counter() - t0:.1f}s)",
                        flush=True,
                    )

            # Final flushes
            if plain_con is not None:
                if poem_batch_sql:
                    plain_con.executemany(
                        "INSERT INTO poems VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        poem_batch_sql,
                    )
                    plain_con.executemany(
                        "INSERT INTO poems_body_fts(rowid, body_norm) VALUES (?,?)",
                        fts_batch_sql,
                    )
                    poem_batch_sql.clear()
                    fts_batch_sql.clear()
                plain_con.executemany(
                    "INSERT OR IGNORE INTO collection_poems VALUES (?,?)",
                    [(cp["collection_id"], cp["poem_id"]) for cp in collection_poems],
                )
                if feeling_verses_raw:
                    plain_con.executemany(
                        "INSERT OR IGNORE INTO feeling_verses VALUES (?,?,?,?)",
                        feeling_verses_raw,
                    )
                plain_con.executemany(
                    "INSERT INTO featured_verses VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    [
                        (
                            fv["id"],
                            fv["poem_id"],
                            fv["poet_id"],
                            fv["era_id"],
                            fv["verse_index"],
                            fv["verse_count"],
                            fv["sadr"],
                            fv["ajuz"],
                            fv["poet_name"],
                            fv["era_name"],
                            fv["category"],
                            fv["tag"],
                        )
                        for fv in featured_verses
                    ],
                )
                plain_con.commit()

            if poems_pq_writer is not None:
                if poem_batch_pa:
                    poems_pq_writer.write_table(
                        pa.Table.from_pylist(poem_batch_pa, schema=poems_pa_schema)
                    )
                    poem_batch_pa.clear()
                poems_pq_writer.close()

            if verses_pq_writer is not None:
                if verse_batch_pa:
                    verses_pq_writer.write_table(
                        pa.Table.from_pylist(verse_batch_pa, schema=verses_pa_schema)
                    )
                    verse_batch_pa.clear()
                verses_pq_writer.close()

        con.close()

        # Export Enriched Collections Bundle (`dist/collections.json`)
        collections_enriched = []
        poems_by_cid: dict[int, list[dict[str, Any]]] = {}
        for cp in collection_poems:
            summary = collection_poem_summary.get(cp["poem_id"])
            if summary:
                poems_by_cid.setdefault(cp["collection_id"], []).append(summary)
        for col in collections:
            collections_enriched.append(
                {
                    **col,
                    "poems": poems_by_cid.get(col["id"], []),
                }
            )
        (dist_dir / "collections.json").write_text(
            json.dumps(collections_enriched, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Export Enriched Feeling Verses (`feeling_verses.jsonl.gz`, `.csv.gz`, `.parquet`, & sample)
        feeling_verses_enriched.sort(
            key=lambda x: (x["feeling_id"], -x["rank_score"], x["poem_id"])
        )
        if feeling_verses_enriched:
            fv_cols = [
                "feeling_id",
                "feeling_slug",
                "feeling_name",
                "poem_id",
                "poet_id",
                "poet_name",
                "era_name",
                "verse_index",
                "rank_score",
                "sadr",
                "ajuz",
            ]
            with gzip.open(
                dist_dir / "feeling_verses.jsonl.gz", "wt", encoding="utf-8", compresslevel=6
            ) as f:
                for fv in feeling_verses_enriched:
                    f.write(json.dumps(fv, ensure_ascii=False) + "\n")
            with gzip.open(
                dist_dir / "feeling_verses.csv.gz",
                "wt",
                encoding="utf-8",
                newline="",
                compresslevel=6,
            ) as f:
                w = csv.DictWriter(f, fieldnames=fv_cols)
                w.writeheader()
                w.writerows(feeling_verses_enriched)
            if pa is not None and pq is not None:
                fv_schema = pa.schema(
                    [
                        ("feeling_id", pa.int16()),
                        ("feeling_slug", pa.string()),
                        ("feeling_name", pa.string()),
                        ("poem_id", pa.int32()),
                        ("poet_id", pa.int32()),
                        ("poet_name", pa.string()),
                        ("era_name", pa.string()),
                        ("verse_index", pa.int32()),
                        ("rank_score", pa.int32()),
                        ("sadr", pa.string()),
                        ("ajuz", pa.string()),
                    ]
                )
                pq.write_table(
                    pa.Table.from_pylist(feeling_verses_enriched, schema=fv_schema),
                    dist_dir / "feeling_verses.parquet",
                    compression="zstd",
                    compression_level=9,
                )
            # Sample top 2 verses per feeling for immediate in-repo exploration
            fv_sample: list[dict[str, Any]] = []
            seen_f: dict[int, int] = {}
            for fv in feeling_verses_enriched:
                fid = fv["feeling_id"]
                if seen_f.get(fid, 0) < 2:
                    seen_f[fid] = seen_f.get(fid, 0) + 1
                    fv_sample.append(fv)
            (samples_dir / "feeling_verses_sample.json").write_text(
                json.dumps(fv_sample, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

        # Close and archive era JSON files into tar.zst
        print("[6/8] Archiving era-partitioned JSON bundle...", flush=True)
        for _eid, (_epath, ef_fh, _first) in era_files.items():
            ef_fh.write("\n]\n")
            ef_fh.close()

        era_tar_zst = dist_dir / "poems-by-era-json.tar.zst"
        if zstd is not None:
            cctx = zstd.ZstdCompressor(level=10, threads=-1)
            with open(era_tar_zst, "wb") as fout:
                with cctx.stream_writer(fout) as zout:
                    with tarfile.open(fileobj=zout, mode="w|") as tar:
                        for fp in sorted(era_json_dir.glob("*.json")):
                            tar.add(fp, arcname=f"poems_by_era/{fp.name}")
        else:
            subprocess.run(
                [
                    "tar",
                    "--use-compress-program=zstd -10 -T0",
                    "-cf",
                    str(era_tar_zst),
                    "-C",
                    str(tmp_dir),
                    "poems_by_era",
                ],
                check=True,
            )
        shutil.rmtree(era_json_dir, ignore_errors=True)

        # Finalize Plain-Text SQLite DB
        if plain_con is not None:
            print("[7/8] Building FTS5 indexes, optimizing & compressing plain SQLite...", flush=True)
            plain_con.executescript(
                """
                INSERT INTO poems_title_fts(poems_title_fts) VALUES('rebuild');
                INSERT INTO poets_fts(poets_fts) VALUES('rebuild');
                INSERT INTO poems_body_fts(poems_body_fts) VALUES('optimize');
                INSERT INTO poems_title_fts(poems_title_fts) VALUES('optimize');
                INSERT INTO poets_fts(poets_fts) VALUES('optimize');
                """
            )
            plain_meta = [
                ("project", "diwan-al-arab"),
                ("schema_version", "2"),
                ("edition", "diwan_al_arab_plain_utf8"),
                ("release_tag", release_tag),
                ("dataset_repository", f"https://github.com/{repo_slug}"),
                ("built_at_utc", dt.datetime.now(dt.timezone.utc).isoformat()),
                ("era_count", str(len(eras))),
                ("meter_count", str(len(meters))),
                ("theme_count", str(len(themes))),
                ("rhyme_count", str(len(rhymes))),
                ("collection_count", str(len(collections))),
                ("feeling_count", str(len(feelings))),
                ("feeling_verse_count", str(len(feeling_verses_enriched))),
                ("poet_count", str(len(poets))),
                ("poem_count", str(poems_exported)),
                ("verse_count", str(verses_exported)),
                ("featured_verse_count", str(len(featured_verses))),
            ]
            plain_con.executemany(
                "INSERT OR REPLACE INTO metadata(key, value) VALUES (?,?)", plain_meta
            )
            plain_con.execute("ANALYZE")
            plain_con.commit()
            plain_con.execute("VACUUM")
            qc = plain_con.execute("PRAGMA quick_check").fetchone()[0]
            if qc != "ok":
                raise RuntimeError(f"Plain SQLite integrity failed: {qc}")
            plain_con.close()

            print(
                f"      Plain SQLite uncompressed: {plain_db_path.stat().st_size / 1048576:.1f} MB — compressing to .xz...",
                flush=True,
            )
            compress_xz(plain_db_path, dist_dir / "diwan-al-arab-plain.db.xz", preset=6)
            plain_db_path.unlink(missing_ok=True)

        # Write unified taxonomies.json + stats.json
        stats = {
            "project": "Diwan Al-Arab — ديوان العرب",
            "release_tag": release_tag,
            "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "repository": f"https://github.com/{repo_slug}",
            "counts": {
                "verses": verses_exported,
                "poems": poems_exported,
                "poets": len(poets),
                "eras": len(eras),
                "meters": len(meters),
                "rhymes": len(rhymes),
                "themes": len(themes),
                "poem_types": len(poem_types),
                "collections": len(collections),
                "collection_poems": len(collection_poems),
                "feelings": len(feelings),
                "feeling_verses": len(feeling_verses_enriched),
                "featured_verses": len(featured_verses),
            },
        }
        (tax_dir / "stats.json").write_text(
            json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        taxonomies_bundle = {
            "stats": stats["counts"],
            "eras": eras,
            "meters": meters,
            "themes": themes,
            "rhymes": rhymes,
            "poem_types": poem_types,
            "collections": collections,
            "feelings": feelings,
        }
        (dist_dir / "taxonomies.json").write_text(
            json.dumps(taxonomies_bundle, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Write in-repo samples
        (samples_dir / "poems_sample.json").write_text(
            json.dumps(sample_poems, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        with open(samples_dir / "poems_sample.jsonl", "w", encoding="utf-8") as f:
            for sp in sample_poems:
                f.write(json.dumps(sp, ensure_ascii=False) + "\n")
        with open(samples_dir / "verses_sample.jsonl", "w", encoding="utf-8") as f:
            for sv in sample_verses:
                f.write(json.dumps(sv, ensure_ascii=False) + "\n")
        with open(samples_dir / "poems_sample.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(poem_csv_cols)
            for sp in sample_poems:
                body_str = "\n".join(
                    f"{v['sadr']}\t{v['ajuz']}" if v["ajuz"] else v["sadr"]
                    for v in sp["verses"]
                )
                w.writerow(
                    [
                        sp["id"], sp["slug"], sp["title"], sp["poet_id"], sp["poet_name"],
                        sp["era_id"], sp["era_name"], sp["meter_id"], sp["meter_name"],
                        sp["theme_id"] or "", sp["theme_name"], sp["rhyme_id"],
                        sp["rhyme_letter"], sp["poem_type_name"], sp["verse_count"],
                        int(sp["has_diacritics"]), int(sp["is_free_verse"]), body_str,
                    ]
                )
        if pa is not None and pq is not None and sample_poems:
            flat_samples = [
                {
                    "id": sp["id"],
                    "slug": sp["slug"],
                    "title": sp["title"],
                    "title_norm": sp["title_norm"],
                    "poet_id": sp["poet_id"],
                    "poet_name": sp["poet_name"],
                    "era_id": sp["era_id"],
                    "era_name": sp["era_name"],
                    "meter_id": sp["meter_id"],
                    "meter_name": sp["meter_name"],
                    "theme_id": sp["theme_id"],
                    "theme_name": sp["theme_name"],
                    "rhyme_id": sp["rhyme_id"],
                    "rhyme_name": sp["rhyme_name"],
                    "rhyme_letter": sp["rhyme_letter"],
                    "poem_type_id": sp["poem_type_id"],
                    "poem_type_name": sp["poem_type_name"],
                    "meter_note": sp["meter_note"],
                    "verse_count": sp["verse_count"],
                    "has_diacritics": sp["has_diacritics"],
                    "is_free_verse": sp["is_free_verse"],
                    "body": "\n".join(
                        f"{v['sadr']}\t{v['ajuz']}" if v["ajuz"] else v["sadr"]
                        for v in sp["verses"]
                    ),
                }
                for sp in sample_poems
            ]
            pq.write_table(
                pa.Table.from_pylist(flat_samples, schema=poems_pa_schema),
                samples_dir / "poems_sample.parquet",
                compression="zstd",
            )

        # ── Step 8: Checksums, Manifest & Croissant JSON-LD ───────────────────
        print("[8/8] Computing SHA-256 checksums, manifest.json & croissant.json...", flush=True)
        assets_meta: list[dict[str, Any]] = []
        sha_lines: list[str] = []
        base_dl = f"https://github.com/{repo_slug}/releases/download/{release_tag}"

        for asset in sorted(dist_dir.iterdir()):
            if not asset.is_file() or asset.name in {"SHA256SUMS.txt", "manifest.json", "croissant.json"}:
                continue
            digest = sha256_file(asset)
            size_bytes = asset.stat().st_size
            sha_lines.append(f"{digest}  {asset.name}")
            assets_meta.append(
                {
                    "name": asset.name,
                    "size_bytes": size_bytes,
                    "size_mb": round(size_bytes / (1024 * 1024), 2),
                    "sha256": digest,
                    "download_url": f"{base_dl}/{asset.name}",
                }
            )

        manifest = {
            **stats,
            "elapsed_seconds": round(time.perf_counter() - t0, 1),
            "assets": assets_meta,
        }
        manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
        (dist_dir / "manifest.json").write_text(manifest_text, encoding="utf-8")
        (repo_root / "data" / "manifest.json").write_text(manifest_text, encoding="utf-8")

        croissant = build_croissant_metadata(manifest, repo_slug=repo_slug, release_tag=release_tag)
        croissant_text = json.dumps(croissant, ensure_ascii=False, indent=2) + "\n"
        (dist_dir / "croissant.json").write_text(croissant_text, encoding="utf-8")
        (repo_root / "data" / "croissant.json").write_text(croissant_text, encoding="utf-8")

        for extra_name in ["manifest.json", "croissant.json"]:
            efp = dist_dir / extra_name
            sha_lines.append(f"{sha256_file(efp)}  {extra_name}")
        (dist_dir / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

        print(
            f"DONE in {time.perf_counter() - t0:.1f}s — exported {poems_exported:,} poems, "
            f"{verses_exported:,} verses, {len(poets):,} poets across {len(assets_meta) + 2} release assets!",
            flush=True,
        )
        return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Diwan Al-Arab open Arabic poetry corpus into all formats")
    parser.add_argument("--input", type=Path, required=True, help="Path to source SQLite corpus (.db|.xz|.gz)")
    parser.add_argument("--dist", type=Path, default=Path("dist"), help="Output release directory")
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="Repository root for data/ & samples/")
    parser.add_argument("--tag", type=str, default="v2.0.0", help="Release tag for manifest download URLs")
    parser.add_argument("--repo", type=str, default="Hzifa33/diwan-al-arab", help="GitHub owner/repo")
    parser.add_argument("--skip-plain-sqlite", action="store_true", help="Skip building plain SQLite DB")
    parser.add_argument("--sample-limit", type=int, default=100, help="Number of poems in in-repo samples/")
    args = parser.parse_args()

    export_all(
        input_path=args.input,
        dist_dir=args.dist,
        repo_root=args.repo_root,
        release_tag=args.tag,
        repo_slug=args.repo,
        skip_plain_sqlite=args.skip_plain_sqlite,
        sample_limit=args.sample_limit,
    )


if __name__ == "__main__":
    main()
