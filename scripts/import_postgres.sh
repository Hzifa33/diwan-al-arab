#!/usr/bin/env bash
# One-command PostgreSQL importer for Diwan Al-Arab (ديوان العرب)
# Usage: ./scripts/import_postgres.sh "postgresql://user:pass@localhost:5432/diwan_al_arab" ./downloads
set -euo pipefail

DB_URL="${1:?Usage: $0 <DATABASE_URL> [DOWNLOAD_DIR]}"
DATA_DIR="${2:-./downloads}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "==> Applying PostgreSQL schema..."
psql "$DB_URL" -v ON_ERROR_STOP=1 -f "$ROOT_DIR/schemas/postgresql.sql"

echo "==> Importing taxonomies & anthologies from data/taxonomies/*.json..."
python3 - "$DB_URL" "$ROOT_DIR/data/taxonomies" <<'PY'
import json, subprocess, sys
from pathlib import Path

db_url, tax_dir = sys.argv[1], Path(sys.argv[2])

def esc(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"

sql = ["BEGIN;"]
for tbl, cols in [
    ("eras", ["id", "slug", "name", "display_order", "poet_count", "poem_count"]),
    ("meters", ["id", "slug", "name", "poem_count"]),
    ("themes", ["id", "slug", "name", "poem_count"]),
    ("rhymes", ["id", "name", "letter", "poem_count"]),
    ("poem_types", ["id", "slug", "name", "poem_count"]),
    ("collections", ["id", "slug", "name", "poem_count"]),
    ("feelings", ["id", "slug", "name", "wheel_term", "parent_slug", "verse_count"]),
]:
    fp = tax_dir / f"{tbl}.json"
    if not fp.exists():
        continue
    rows = json.loads(fp.read_text(encoding="utf-8"))
    for r in rows:
        vals = ", ".join(esc(r.get(c)) for c in cols)
        sql.append(f"INSERT INTO {tbl} ({', '.join(cols)}) VALUES ({vals}) ON CONFLICT (id) DO NOTHING;")
sql.append("COMMIT;")
subprocess.run(["psql", db_url, "-v", "ON_ERROR_STOP=1"], input="\n".join(sql), text=True, check=True)
PY

echo "==> Streaming poets.csv.gz..."
gzip -dc "$DATA_DIR/poets.csv.gz" | psql "$DB_URL" -v ON_ERROR_STOP=1 -c \
  "\COPY poets (id, slug, era_id, era_name, name, name_vocalized, name_norm, nickname, dates_hijri, dates_gregorian, poem_count, verse_count, bio) FROM STDIN WITH (FORMAT csv, HEADER true)"

echo "==> Streaming poems.csv.zst..."
zstd -dc "$DATA_DIR/poems.csv.zst" | psql "$DB_URL" -v ON_ERROR_STOP=1 -c \
  "\COPY poems (id, slug, title, poet_id, poet_name, era_id, era_name, meter_id, meter_name, theme_id, theme_name, rhyme_id, rhyme_letter, poem_type_name, verse_count, has_diacritics, is_free_verse, body) FROM STDIN WITH (FORMAT csv, HEADER true)"

if [ -f "$DATA_DIR/feeling_verses.csv.gz" ]; then
  echo "==> Streaming feeling_verses.csv.gz..."
  gzip -dc "$DATA_DIR/feeling_verses.csv.gz" | psql "$DB_URL" -v ON_ERROR_STOP=1 -c \
    "\COPY feeling_verses (feeling_id, feeling_slug, feeling_name, poem_id, poet_id, poet_name, era_name, verse_index, rank_score, sadr, ajuz) FROM STDIN WITH (FORMAT csv, HEADER true)"
fi

echo "==> Importing featured_verses.csv..."
psql "$DB_URL" -v ON_ERROR_STOP=1 -c \
  "\COPY featured_verses FROM '$DATA_DIR/featured_verses.csv' WITH (FORMAT csv, HEADER true)"

echo "==> Done! Running ANALYZE..."
psql "$DB_URL" -c "ANALYZE;"
echo "✓ Diwan Al-Arab imported successfully into PostgreSQL."
