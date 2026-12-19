#!/usr/bin/env bash
# One-command MongoDB importer for Diwan Al-Arab (ديوان العرب)
# Usage: ./scripts/import_mongodb.sh "mongodb://localhost:27017/diwan_al_arab" ./downloads
set -euo pipefail

MONGO_URI="${1:?Usage: $0 <MONGODB_URI> [DOWNLOAD_DIR]}"
DATA_DIR="${2:-./downloads}"

echo "==> Importing poets.jsonl.gz into collection 'poets'..."
gzip -dc "$DATA_DIR/poets.jsonl.gz" | mongoimport --uri="$MONGO_URI" --collection=poets --drop

echo "==> Importing poems.jsonl.zst into collection 'poems'..."
zstd -dc "$DATA_DIR/poems.jsonl.zst" | mongoimport --uri="$MONGO_URI" --collection=poems --drop

if [ -f "$DATA_DIR/feeling_verses.jsonl.gz" ]; then
  echo "==> Importing feeling_verses.jsonl.gz into collection 'feeling_verses'..."
  gzip -dc "$DATA_DIR/feeling_verses.jsonl.gz" | mongoimport --uri="$MONGO_URI" --collection=feeling_verses --drop
fi

if [ -f "$DATA_DIR/collections.json" ]; then
  echo "==> Importing collections.json into collection 'collections'..."
  mongoimport --uri="$MONGO_URI" --collection=collections --jsonArray --drop --file="$DATA_DIR/collections.json"
fi

echo "==> Importing featured_verses.json into collection 'featured_verses'..."
mongoimport --uri="$MONGO_URI" --collection=featured_verses --jsonArray --drop --file="$DATA_DIR/featured_verses.json"

echo "✓ Diwan Al-Arab imported successfully into MongoDB!"
