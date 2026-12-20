<div align="center">

<img src="assets/hero-banner.png" alt="Diwan Al-Arab — The Largest Open-Source Arabic Poetry Corpus" width="100%" />

<h3>✦ Diwan Al-Arab (ديوان العرب) — The Largest Open-Source Arabic Poetry Corpus & Developer Library ✦</h3>

<p>
  <a href="README.md">العربية</a> &nbsp;•&nbsp;
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/tag/v2.0.0">Releases (v2.0.0)</a> &nbsp;•&nbsp;
  <a href="docs/FORMATS.md">Formats Guide</a> &nbsp;•&nbsp;
  <a href="docs/ENCODING.md">Encoding Spec</a> &nbsp;•&nbsp;
  <a href="CITATION.cff">Cite Dataset</a>
</p>

</div>

---

## Overview

**Diwan Al-Arab** (`ديوان العرب`) is an independent, open-source Arabic poetry encyclopedia and machine-learning corpus spanning 15+ centuries of Arabic literature — from Pre-Islamic (*Jahili*) *Mu'allaqat* and Abbasid/Andalusian classics to modern and contemporary Arabic verse.

The **`v2.0.0`** corpus encompasses:
- **5,633,690 verses** split into hemistichs (`sadr` & `ajuz`) with preserved vocalization (*tashkeel*).
- **339,733 unique poems** deduplicated and tagged by era, Khalil prosodic meter, theme, rhyme, and form.
- **17,245 poets** with biographies, nicknames, and Hijri/Gregorian dates.
- **13 literary eras · 47 prosodic meters · 32 rhymes · 10 themes · 16 curated literary anthologies**.
- **127-emotion Feelings Atlas** mapped to **26,377 ranked verses**, plus **172 curated masterpieces**.

Lightweight reference taxonomies (`data/taxonomies/`), MLCommons Croissant metadata (`data/croissant.json`), and a balanced 100-poem vocalized sample (`samples/`) are committed directly to the repository for zero-download exploration.

---

## Release Formats (`v2.0.0`)

Click any format card below to download directly, or browse all **21 SHA-256 verified assets** on the [v2.0.0 Release Page](https://github.com/Hzifa33/diwan-al-arab/releases/tag/v2.0.0):

<div align="center">

<p>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-plain.db.xz"><img src="assets/cards/en/fmt-sqlite.png" width="160" height="82" alt="SQLite UTF-8 + FTS5" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-compact.db.xz"><img src="assets/cards/en/fmt-sqlite-compact.png" width="160" height="82" alt="SQLite Mobile Compact" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.parquet"><img src="assets/cards/en/fmt-parquet.png" width="160" height="82" alt="Apache Parquet" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.jsonl.zst"><img src="assets/cards/en/fmt-jsonl.png" width="160" height="82" alt="Streaming JSONL" /></a>
  <br />
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems-by-era-json.tar.zst"><img src="assets/cards/en/fmt-json.png" width="160" height="82" alt="JSON by Era" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.csv.zst"><img src="assets/cards/en/fmt-csv.png" width="160" height="82" alt="CSV & SQL DDL" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/collections.json"><img src="assets/cards/en/fmt-feelings.png" width="160" height="82" alt="Feelings & Anthologies" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/corpus-plain-text.txt.zst"><img src="assets/cards/en/fmt-text.png" width="160" height="82" alt="Plain Text Corpus" /></a>
</p>

</div>

<details>
<summary><b>View all 21 release assets</b></summary>

- **SQLite:** [`diwan-al-arab-plain.db.xz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-plain.db.xz) (`191.2 MB`, UTF-8 + FTS5) · [`diwan-al-arab-compact.db.xz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-compact.db.xz) (`134.6 MB`, lossless `arabic1b` mobile edition)
- **Apache Parquet:** [`poems.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.parquet) (`162.7 MB`) · [`verses.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.parquet) (`165.4 MB`) · [`poets.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.parquet) (`6.5 MB`) · [`feeling_verses.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.parquet) (`1.0 MB`)
- **JSONL (NDJSON):** [`poems.jsonl.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.jsonl.zst) (`167.1 MB`) · [`verses.jsonl.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.jsonl.zst) (`175.2 MB`) · [`poets.jsonl.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.jsonl.gz) (`7.5 MB`) · [`feeling_verses.jsonl.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.jsonl.gz) (`1.7 MB`)
- **Structured JSON:** [`poems-by-era-json.tar.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems-by-era-json.tar.zst) (`162.6 MB`) · [`poets.json.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.json.gz) (`7.5 MB`) · [`collections.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/collections.json) (`240 KB`) · [`taxonomies.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/taxonomies.json) (`37 KB`) · [`featured_verses.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/featured_verses.json) (`80 KB`)
- **CSV:** [`poems.csv.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.csv.zst) (`153.4 MB`) · [`verses.csv.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.csv.zst) (`161.2 MB`) · [`poets.csv.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.csv.gz) (`7.2 MB`) · [`feeling_verses.csv.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.csv.gz) (`1.5 MB`) · [`featured_verses.csv`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/featured_verses.csv) (`45 KB`)
- **Plain Text & Metadata:** [`corpus-plain-text.txt.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/corpus-plain-text.txt.zst) (`149.0 MB`) · [`manifest.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/manifest.json) · [`croissant.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/croissant.json) · [`SHA256SUMS.txt`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/SHA256SUMS.txt)

</details>

---

## Quick Start

```bash
# Explore immediately using in-repo samples (zero download required)
python3 -m sdk.python.diwan_al_arab stats
python3 -m sdk.python.diwan_al_arab random

# Download the full UTF-8 + FTS5 SQLite edition
gh release download v2.0.0 -R Hzifa33/diwan-al-arab -p "diwan-al-arab-plain.db.xz" -D downloads/
xz -d downloads/diwan-al-arab-plain.db.xz
```

```python
from sdk.python.diwan_al_arab import DiwanDB

with DiwanDB("downloads/diwan-al-arab-plain.db") as db:
    for hit in db.search("قفا نبك", limit=5):
        print(hit["poet_name"], "—", hit["title"])
```

```python
import duckdb
duckdb.sql("SELECT era_name, COUNT(*) AS poems FROM 'downloads/poems.parquet' GROUP BY 1 ORDER BY 2 DESC").show()
```

---

## Repository Structure

- `sdk/` — Zero-dependency readers, codecs & CLI for Python, JavaScript/TypeScript, and Dart.
- `schemas/` — Production DDL schemas for SQLite, PostgreSQL, MySQL, and JSON Schema (`2020-12`).
- `scripts/` — Multi-format streaming exporter, QA verifier, asset generator, and PostgreSQL/MongoDB importers.
- `examples/` — Ready-to-run DuckDB analytics, Hugging Face Datasets loader, Node.js REST API, and SQL cookbook.
- `data/` & `samples/` — Taxonomies, MLCommons `croissant.json`, `manifest.json`, and 100-poem sample slices.

## License & Citation

Code, schemas, and SDKs are licensed under the **[MIT License](LICENSE)**. See **[`DATA_NOTICE.md`](DATA_NOTICE.md)** and **[`CITATION.cff`](CITATION.cff)** for academic citation metadata.
