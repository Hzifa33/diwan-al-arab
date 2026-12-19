#!/usr/bin/env python3
"""
Automated QA verifier for Diwan Al-Arab (ديوان العرب) multi-format release exports.
Runs inside GitHub Actions before publishing to GitHub Releases.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import sqlite3
import subprocess
import tarfile
import tempfile
from pathlib import Path

import pyarrow.parquet as pq
import zstandard as zstd


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def verify(dist_dir: Path, repo_root: Path) -> None:
    manifest_path = dist_dir / "manifest.json"
    assert manifest_path.exists(), f"Missing {manifest_path}"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    counts = manifest["counts"]

    expected_poems = counts["poems"]
    expected_poets = counts["poets"]
    expected_verses = counts["verses"]
    assert expected_poems > 330_000, f"Unexpected poem count: {expected_poems}"
    assert expected_poets > 17_000, f"Unexpected poet count: {expected_poets}"
    assert expected_verses > 5_500_000, f"Unexpected verse count: {expected_verses}"
    print(f"[QA] Manifest counts: {expected_poems:,} poems | {expected_verses:,} verses | {expected_poets:,} poets")

    # 1. Verify SHA256SUMS.txt & Croissant metadata
    croissant_path = dist_dir / "croissant.json"
    assert croissant_path.exists(), "Missing croissant.json"
    croissant = json.loads(croissant_path.read_text(encoding="utf-8"))
    assert croissant["@type"] == "sc:Dataset"

    sums = (dist_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").strip().splitlines()
    assert len(sums) >= 15, f"Expected >= 15 checksummed assets, got {len(sums)}"
    for line in sums:
        digest, fname = line.split("  ", 1)
        fp = dist_dir / fname
        assert fp.exists(), f"Checksummed file missing: {fname}"
        actual = sha256_file(fp)
        assert actual == digest, f"SHA-256 mismatch for {fname}"
    print(f"[QA] Verified SHA-256 checksums for {len(sums)} assets.")

    # 2. Verify Parquet row counts & Arabic UTF-8
    poems_pq = pq.ParquetFile(dist_dir / "poems.parquet")
    poets_pq = pq.ParquetFile(dist_dir / "poets.parquet")
    verses_pq = pq.ParquetFile(dist_dir / "verses.parquet")
    assert poems_pq.metadata.num_rows == expected_poems
    assert poets_pq.metadata.num_rows == expected_poets
    assert verses_pq.metadata.num_rows == expected_verses
    first_poem = poems_pq.read_row_group(0, columns=["title", "poet_name", "body"]).to_pylist()[0]
    assert "\x7f" not in first_poem["body"], "Raw arabic1b escape leaked into Parquet!"
    assert any("\u0600" <= c <= "\u06FF" for c in first_poem["body"]), "Missing Arabic text in Parquet!"
    if counts.get("feeling_verses", 0) > 0:
        fv_pq = pq.ParquetFile(dist_dir / "feeling_verses.parquet")
        assert fv_pq.metadata.num_rows == counts["feeling_verses"]
    print("[QA] Verified Parquet row counts & UTF-8 integrity.")

    # 3. Verify JSONL streams
    dctx = zstd.ZstdDecompressor()
    with open(dist_dir / "poems.jsonl.zst", "rb") as f:
        with dctx.stream_reader(f) as reader:
            txt = io.TextIOWrapper(reader, encoding="utf-8")
            n_jsonl = 0
            for line in txt:
                if n_jsonl < 5:
                    rec = json.loads(line)
                    assert "verses" in rec and isinstance(rec["verses"], list)
                    assert "title" in rec and "poet_name" in rec
                n_jsonl += 1
    assert n_jsonl == expected_poems, f"poems.jsonl.zst count {n_jsonl} != {expected_poems}"
    print(f"[QA] Verified poems.jsonl.zst ({n_jsonl:,} lines).")

    with gzip.open(dist_dir / "poets.jsonl.gz", "rt", encoding="utf-8") as f:
        n_poets = sum(1 for _ in f)
    assert n_poets == expected_poets, f"poets.jsonl.gz count {n_poets} != {expected_poets}"
    print(f"[QA] Verified poets.jsonl.gz ({n_poets:,} lines).")

    # 4. Verify era-partitioned JSON tar.zst & collections.json
    with open(dist_dir / "poems-by-era-json.tar.zst", "rb") as f:
        with dctx.stream_reader(f) as reader:
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                members = [m.name for m in tar if m.name.endswith(".json")]
    assert len(members) == counts["eras"], f"Expected {counts['eras']} era JSONs, got {len(members)}"
    cols = json.loads((dist_dir / "collections.json").read_text(encoding="utf-8"))
    assert len(cols) == counts["collections"]
    print(f"[QA] Verified poems-by-era-json.tar.zst ({len(members)} era files) & collections.json ({len(cols)} anthologies).")

    # 5. Verify Plain-Text SQLite DB (decompress + schema + FTS5 search)
    plain_xz = dist_dir / "diwan-al-arab-plain.db.xz"
    compact_xz = dist_dir / "diwan-al-arab-compact.db.xz"
    assert plain_xz.exists(), "Missing diwan-al-arab-plain.db.xz"
    assert compact_xz.exists(), "Missing diwan-al-arab-compact.db.xz"
    with tempfile.TemporaryDirectory(prefix="diwan_qa_") as tmp:
        db_path = Path(tmp) / "plain.db"
        with open(db_path, "wb") as fout:
            subprocess.run(["xz", "-dc", "-T0", str(plain_xz)], stdout=fout, check=True)
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        assert con.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        assert con.execute("SELECT COUNT(*) FROM poems").fetchone()[0] == expected_poems
        assert con.execute("SELECT COUNT(*) FROM poets").fetchone()[0] == expected_poets
        assert con.execute("SELECT COUNT(*) FROM collections").fetchone()[0] == counts["collections"]
        hits = con.execute(
            "SELECT p.title, pt.name FROM poems_body_fts f "
            "JOIN poems p ON p.id = f.rowid JOIN poets pt ON pt.id = p.poet_id "
            "WHERE poems_body_fts MATCH 'قفا AND نبك' LIMIT 5"
        ).fetchall()
        assert len(hits) > 0, "FTS5 body search returned zero hits!"
        body_sample = con.execute("SELECT body FROM poems LIMIT 1").fetchone()[0]
        assert any("\u0600" <= c <= "\u06FF" for c in body_sample)
        con.close()
    print(f"[QA] Verified diwan-al-arab-plain.db.xz (FTS5 sample hits: {len(hits)}).")

    # 6. Verify in-repo lightweight taxonomies & samples
    for fn in [
        "eras.json",
        "meters.json",
        "themes.json",
        "rhymes.json",
        "collections.json",
        "collection_poems.json",
        "feelings.json",
        "featured_verses.json",
        "stats.json",
    ]:
        p = repo_root / "data" / "taxonomies" / fn
        assert p.exists() and p.stat().st_size > 10, f"Missing taxonomy {fn}"
    for fn in ["poems_sample.json", "poems_sample.jsonl", "poems_sample.csv", "poems_sample.parquet", "poets_sample.json"]:
        p = repo_root / "samples" / fn
        assert p.exists() and p.stat().st_size > 100, f"Missing sample {fn}"
    print("[QA] ALL CHECKS PASSED 100%!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Diwan Al-Arab dataset exports")
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    args = parser.parse_args()
    verify(args.dist, args.repo_root)


if __name__ == "__main__":
    main()
