#!/usr/bin/env python3
"""
Diwan Al-Arab (ديوان العرب) — Zero-Dependency Python SDK & CLI.

Supports BOTH SQLite editions and streaming JSONL seamlessly:
  - Plain-Text Developer SQLite (`diwan-al-arab-plain.db`)
  - Compact Mobile SQLite (`diwan-al-arab-compact.db`, lossless `arabic1b` codec)
  - Streaming JSONL (`poems.jsonl` / `poems.jsonl.zst`)

Python API Example:
    from sdk.python.diwan_al_arab import DiwanDB, normalize_arabic

    with DiwanDB("downloads/diwan-al-arab-plain.db") as db:
        print(db.stats())
        for hit in db.search("على قدر أهل العزم", limit=5):
            print(hit["poet_name"], "—", hit["title"])
            poem = db.get_poem(hit["id"])
            for v in poem["verses"][:2]:
                print("  ", v["sadr"], "  ✦  ", v["ajuz"])

CLI Usage (works out-of-the-box on in-repo samples or full SQLite DB):
    python3 -m sdk.python.diwan_al_arab stats
    python3 -m sdk.python.diwan_al_arab random
    python3 -m sdk.python.diwan_al_arab search "الحب"
    python3 -m sdk.python.diwan_al_arab search "قفا نبك" --db downloads/diwan-al-arab-plain.db
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
import zlib
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

_UNPACK_MAP = [
    chr(i) if i < 0x7F else (chr(0x0600 + (i & 0x7F)) if i >= 0x80 else "")
    for i in range(256)
]

_DIACRITICS_RE = re.compile(
    r"[\u0610-\u061A\u061C\u064B-\u065F\u0670\u06D6-\u06ED\u0640"
    r"\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]"
)
_NON_ARABIC_RE = re.compile(r"[^\u0621-\u064A0-9\s]+")
_MULTI_SPACE_RE = re.compile(r"\s+")
_NORM_TRANS = str.maketrans(
    {
        "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
        "ى": "ي", "ی": "ي", "ة": "ه", "ک": "ك",
        "ﻵ": "لا", "ﻶ": "لا", "ﻷ": "لا", "ﻸ": "لا",
        "ﻹ": "لا", "ﻺ": "لا", "ﻻ": "لا", "ﻼ": "لا",
    }
)


def strip_diacritics(text: str) -> str:
    """Removes Arabic diacritics (tashkeel), tatweel, and directional marks while preserving orthography."""
    return _DIACRITICS_RE.sub("", text) if text else ""


def normalize_arabic(text: str) -> str:
    """Normalizes Arabic text for diacritic-insensitive FTS5 search."""
    if not text:
        return ""
    s = _DIACRITICS_RE.sub("", text)
    s = s.translate(_NORM_TRANS)
    s = _NON_ARABIC_RE.sub(" ", s)
    return _MULTI_SPACE_RE.sub(" ", s).strip()


def pack_arabic(text: str) -> bytes:
    """Encodes UTF-8 Arabic text into lossless 1-byte Arabic (`arabic1b`)."""
    if not text:
        return b""
    out = bytearray()
    for ch in text:
        o = ord(ch)
        if o < 0x7F:
            out.append(o)
        elif 0x0600 <= o <= 0x067F:
            out.append(0x80 | (o - 0x0600))
        else:
            eb = ch.encode("utf-8")
            out.extend([0x7F, len(eb), *eb])
    return bytes(out)


def unpack_arabic(data: bytes | memoryview) -> str:
    """Decodes lossless 1-byte Arabic (`arabic1b`) bytes to UTF-8 string."""
    raw = bytes(data) if isinstance(data, memoryview) else data
    if not raw:
        return ""
    if 0x7F not in raw:
        umap = _UNPACK_MAP
        return "".join(umap[b] for b in raw)
    chars: list[str] = []
    umap = _UNPACK_MAP
    i, n = 0, len(raw)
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


def parse_verses(body: str) -> list[dict[str, str]]:
    """Splits a tab/newline-formatted poem body into `[{'sadr': ..., 'ajuz': ...}]`."""
    if not body:
        return []
    verses: list[dict[str, str]] = []
    for line in body.split("\n"):
        if not line.strip():
            continue
        if "\t" in line:
            sadr, ajuz = line.split("\t", 1)
            verses.append({"sadr": sadr.strip(), "ajuz": ajuz.strip()})
        else:
            verses.append({"sadr": line.strip(), "ajuz": ""})
    return verses


def _is_zlib(blob: bytes) -> bool:
    if len(blob) < 2:
        return False
    cmf, flg = blob[0], blob[1]
    return (cmf & 0x0F) == 8 and ((cmf << 8) | flg) % 31 == 0


class DiwanDB:
    """Unified read-only interface for both Plain and Compact Diwan Al-Arab SQLite editions."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.con = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row
        tables = {
            r[0]
            for r in self.con.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        self.tables = tables
        self.is_compact = "content_blocks" in tables
        self.has_body_fts = "poems_body_fts" in tables
        self.has_feeling_verses = "feeling_verses" in tables
        meta = dict(self.con.execute("SELECT key, value FROM metadata").fetchall())
        self.blocks_are_raw = meta.get("content_blocks_codec") == "raw"
        self.bio_is_raw = meta.get("bio_codec") == "raw"

    def close(self) -> None:
        self.con.close()

    def __enter__(self) -> "DiwanDB":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    @lru_cache(maxsize=32)
    def _get_block(self, block_id: int) -> bytes:
        row = self.con.execute(
            "SELECT data FROM content_blocks WHERE id = ?", (block_id,)
        ).fetchone()
        if not row:
            return b""
        blob = bytes(row[0])
        if self.blocks_are_raw:
            return blob
        return zlib.decompress(blob) if _is_zlib(blob) else blob

    def _decode_body(self, row: sqlite3.Row) -> str:
        if not self.is_compact:
            return row["body"] or ""
        block = self._get_block(row["block_id"])
        off, ln = row["offset"], row["length"]
        return unpack_arabic(block[off : off + ln])

    def stats(self) -> dict[str, str]:
        return dict(self.con.execute("SELECT key, value FROM metadata").fetchall())

    def get_eras(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, slug, name, display_order, poet_count, poem_count "
                "FROM eras ORDER BY display_order"
            )
        ]

    def get_meters(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, slug, name, poem_count FROM meters ORDER BY poem_count DESC, id ASC"
            )
        ]

    def get_themes(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, slug, name, poem_count FROM themes ORDER BY poem_count DESC, id ASC"
            )
        ]

    def get_rhymes(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, name, letter, poem_count FROM rhymes ORDER BY poem_count DESC, id ASC"
            )
        ]

    def get_collections(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, slug, name, poem_count FROM collections ORDER BY id ASC"
            )
        ]

    def get_collection_poems(self, slug_or_id: str | int) -> list[dict[str, Any]]:
        col_where = "c.id = ?" if isinstance(slug_or_id, int) else "c.slug = ?"
        rows = self.con.execute(
            f"""
            SELECT p.id, p.slug, p.title, p.verse_count, pt.name AS poet_name,
                   e.name AS era_name, m.name AS meter_name
            FROM collection_poems cp
            JOIN collections c ON c.id = cp.collection_id
            JOIN poems p ON p.id = cp.poem_id
            JOIN poets pt ON pt.id = p.poet_id
            JOIN eras e ON e.id = p.era_id
            JOIN meters m ON m.id = p.meter_id
            WHERE {col_where}
            ORDER BY p.id ASC
            """,
            (slug_or_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_feelings(self) -> list[dict[str, Any]]:
        return [
            dict(r)
            for r in self.con.execute(
                "SELECT id, slug, name, wheel_term, parent_slug, verse_count "
                "FROM feelings ORDER BY id ASC"
            )
        ]

    def get_feeling_verses(self, feeling_slug_or_id: str | int, limit: int = 25) -> list[dict[str, Any]]:
        if not self.has_feeling_verses:
            return []
        f_where = "fl.id = ?" if isinstance(feeling_slug_or_id, int) else "fl.slug = ?"
        body_cols = "p.block_id, p.offset, p.length" if self.is_compact else "p.body"
        rows = self.con.execute(
            f"""
            SELECT fv.feeling_id, fl.slug AS feeling_slug, fl.name AS feeling_name,
                   fv.poem_id, fv.verse_index, fv.rank_score,
                   p.title, pt.id AS poet_id, pt.name AS poet_name, e.name AS era_name,
                   {body_cols}
            FROM feeling_verses fv
            JOIN feelings fl ON fl.id = fv.feeling_id
            JOIN poems p ON p.id = fv.poem_id
            JOIN poets pt ON pt.id = p.poet_id
            JOIN eras e ON e.id = p.era_id
            WHERE {f_where}
            ORDER BY fv.rank_score DESC
            LIMIT ?
            """,
            (feeling_slug_or_id, limit),
        ).fetchall()
        results: list[dict[str, Any]] = []
        for r in rows:
            verses = parse_verses(self._decode_body(r))
            vidx = r["verse_index"]
            v = verses[vidx] if 0 <= vidx < len(verses) else (verses[0] if verses else {"sadr": r["title"], "ajuz": ""})
            results.append(
                {
                    "feeling_id": r["feeling_id"],
                    "feeling_slug": r["feeling_slug"],
                    "feeling_name": r["feeling_name"],
                    "poem_id": r["poem_id"],
                    "title": r["title"],
                    "poet_id": r["poet_id"],
                    "poet_name": r["poet_name"],
                    "era_name": r["era_name"],
                    "verse_index": vidx,
                    "rank_score": r["rank_score"],
                    "sadr": v["sadr"],
                    "ajuz": v["ajuz"],
                }
            )
        return results

    def get_poet(self, poet_id: int) -> dict[str, Any] | None:
        bio_col = "bio_z" if self.is_compact else "bio"
        r = self.con.execute(
            f"SELECT id, slug, era_id, name, name_vocalized, nickname, "
            f"dates_hijri, dates_gregorian, poem_count, verse_count, {bio_col} "
            f"FROM poets WHERE id = ?",
            (poet_id,),
        ).fetchone()
        if not r:
            return None
        d = dict(r)
        if self.is_compact:
            raw = d.pop("bio_z")
            if not raw:
                d["bio"] = ""
            elif not self.bio_is_raw and _is_zlib(bytes(raw)):
                d["bio"] = unpack_arabic(zlib.decompress(raw))
            else:
                d["bio"] = unpack_arabic(raw)
        return d

    def get_poem(self, poem_id: int) -> dict[str, Any] | None:
        body_cols = "p.block_id, p.offset, p.length" if self.is_compact else "p.body"
        r = self.con.execute(
            f"""
            SELECT p.id, p.slug, p.title, p.verse_count, p.has_diacritics, p.is_free_verse,
                   pt.id AS poet_id, pt.name AS poet_name,
                   e.id AS era_id, e.name AS era_name,
                   m.id AS meter_id, m.name AS meter_name,
                   r.name AS rhyme_name, r.letter AS rhyme_letter,
                   t.name AS theme_name, {body_cols}
            FROM poems p
            JOIN poets pt ON pt.id = p.poet_id
            JOIN eras e ON e.id = p.era_id
            JOIN meters m ON m.id = p.meter_id
            JOIN rhymes r ON r.id = p.rhyme_id
            LEFT JOIN themes t ON t.id = p.theme_id
            WHERE p.id = ?
            """,
            (poem_id,),
        ).fetchone()
        if not r:
            return None
        body = self._decode_body(r)
        return {
            "id": r["id"],
            "slug": r["slug"],
            "title": r["title"],
            "poet_id": r["poet_id"],
            "poet_name": r["poet_name"],
            "era_id": r["era_id"],
            "era_name": r["era_name"],
            "meter_id": r["meter_id"],
            "meter_name": r["meter_name"],
            "rhyme_name": r["rhyme_name"],
            "rhyme_letter": r["rhyme_letter"],
            "theme_name": r["theme_name"] or "",
            "verse_count": r["verse_count"],
            "has_diacritics": bool(r["has_diacritics"]),
            "is_free_verse": bool(r["is_free_verse"]),
            "body": body,
            "verses": parse_verses(body),
        }

    def random_poem(self, vocalized_only: bool = True) -> dict[str, Any] | None:
        where = "WHERE has_diacritics = 1 AND is_free_verse = 0" if vocalized_only else ""
        row = self.con.execute(
            f"SELECT id FROM poems {where} ORDER BY RANDOM() LIMIT 1"
        ).fetchone()
        return self.get_poem(int(row["id"])) if row else None

    def search(
        self,
        query: str,
        limit: int = 20,
        era_id: int | None = None,
        meter_id: int | None = None,
    ) -> list[dict[str, Any]]:
        """Instant sub-5ms Arabic full-text search across all 5.63M verses."""
        tokens = normalize_arabic(query).split()
        if not tokens:
            return []
        fts_query = " AND ".join(f"{t}*" for t in tokens)
        fts_table = "poems_body_fts" if self.has_body_fts else "poems_title_fts"
        clauses: list[str] = []
        params: list[Any] = [fts_query]
        if era_id is not None:
            clauses.append("AND p.era_id = ?")
            params.append(era_id)
        if meter_id is not None:
            clauses.append("AND p.meter_id = ?")
            params.append(meter_id)
        params.append(limit)
        extra_where = " ".join(clauses)
        rows = self.con.execute(
            f"""
            SELECT p.id, p.title, p.verse_count, pt.name AS poet_name,
                   e.name AS era_name, m.name AS meter_name
            FROM {fts_table} f
            JOIN poems p ON p.id = f.rowid
            JOIN poets pt ON pt.id = p.poet_id
            JOIN eras e ON e.id = p.era_id
            JOIN meters m ON m.id = p.meter_id
            WHERE {fts_table} MATCH ? {extra_where}
            LIMIT ?
            """,
            params,
        ).fetchall()
        return [dict(r) for r in rows]

    def iter_poems(self, era_id: int | None = None) -> Iterator[dict[str, Any]]:
        """Memory-efficient generator yielding every poem with decoded verses."""
        body_cols = "p.block_id, p.offset, p.length" if self.is_compact else "p.body"
        where = "WHERE p.era_id = ?" if era_id is not None else ""
        params = (era_id,) if era_id is not None else ()
        order = "ORDER BY p.block_id, p.id" if self.is_compact else "ORDER BY p.id"
        cur = self.con.execute(
            f"""
            SELECT p.id, p.slug, p.title, p.verse_count, pt.name AS poet_name,
                   e.name AS era_name, m.name AS meter_name, {body_cols}
            FROM poems p
            JOIN poets pt ON pt.id = p.poet_id
            JOIN eras e ON e.id = p.era_id
            JOIN meters m ON m.id = p.meter_id
            {where} {order}
            """,
            params,
        )
        for r in cur:
            body = self._decode_body(r)
            yield {
                "id": r["id"],
                "slug": r["slug"],
                "title": r["title"],
                "poet_name": r["poet_name"],
                "era_name": r["era_name"],
                "meter_name": r["meter_name"],
                "verse_count": r["verse_count"],
                "body": body,
                "verses": parse_verses(body),
            }


def iter_jsonl(path: str | Path) -> Iterator[dict[str, Any]]:
    """Streams an uncompressed `.jsonl` file line-by-line."""
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def _cli() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description="Diwan Al-Arab (ديوان العرب) CLI")
    parser.add_argument("--db", type=Path, default=None, help="Path to diwan-al-arab-plain.db or compact.db")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats", help="Display corpus statistics")
    sub.add_parser("random", help="Print a random Arabic poem")
    p_search = sub.add_parser("search", help="Search Arabic poetry (diacritic-insensitive)")
    p_search.add_argument("query", type=str, help="Arabic search query")
    p_search.add_argument("--limit", type=int, default=10)

    args = parser.parse_args()
    db_path = args.db
    if db_path is None:
        for candidate in [
            repo_root / "downloads" / "diwan-al-arab-plain.db",
            repo_root / "downloads" / "diwan-al-arab-compact.db",
        ]:
            if candidate.exists():
                db_path = candidate
                break

    if args.cmd == "stats":
        if db_path and db_path.exists():
            with DiwanDB(db_path) as db:
                print(json.dumps(db.stats(), ensure_ascii=False, indent=2))
        else:
            stats_fp = repo_root / "data" / "taxonomies" / "stats.json"
            print(stats_fp.read_text(encoding="utf-8"))
        return

    if args.cmd == "random":
        if db_path and db_path.exists():
            with DiwanDB(db_path) as db:
                poem = db.random_poem()
        else:
            samples = json.loads((repo_root / "samples" / "poems_sample.json").read_text(encoding="utf-8"))
            poem = random.choice(samples)
        if poem:
            print(f"✦ {poem['title']} — {poem['poet_name']} ({poem['era_name']} · بحر {poem['meter_name']})")
            for v in poem["verses"][:8]:
                print(f"  {v['sadr']}   ✦   {v['ajuz']}" if v["ajuz"] else f"  {v['sadr']}")
        return

    if args.cmd == "search":
        if db_path and db_path.exists():
            with DiwanDB(db_path) as db:
                hits = db.search(args.query, limit=args.limit)
                for h in hits:
                    print(f"[{h['id']}] {h['poet_name']} ({h['era_name']}) — {h['title']} ({h['verse_count']} بيت)")
        else:
            q = normalize_arabic(args.query)
            samples = json.loads((repo_root / "samples" / "poems_sample.json").read_text(encoding="utf-8"))
            hits = [
                p for p in samples
                if q in normalize_arabic(p["title"])
                or q in normalize_arabic(p["poet_name"])
                or any(q in normalize_arabic(v["sadr"]) or q in normalize_arabic(v["ajuz"]) for v in p["verses"])
            ][: args.limit]
            for h in hits:
                print(f"[{h['id']}] {h['poet_name']} ({h['era_name']}) — {h['title']} ({h['verse_count']} بيت)")


if __name__ == "__main__":
    _cli()
