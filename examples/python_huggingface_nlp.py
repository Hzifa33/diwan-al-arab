#!/usr/bin/env python3
"""
Load Diwan Al-Arab (ديوان العرب) directly into Hugging Face Datasets for Arabic LLM fine-tuning,
prosodic meter classification (العروض), automatic diacritization (التشكيل الآلي), or RAG embeddings.

Install:
    pip install datasets pyarrow
"""

from datasets import load_dataset

# Option A: Load directly from local downloaded Parquet (or remote GitHub Release URL!)
ds = load_dataset("parquet", data_files={"train": "downloads/poems.parquet"})
print(ds)

# Option B: Filter vocalized classical poems (ideal for Arabic diacritization & prosody models!)
vocalized_classical = ds["train"].filter(
    lambda row: row["has_diacritics"] and not row["is_free_verse"] and row["verse_count"] >= 4
)
print(f"Vocalized classical poems ready for training: {len(vocalized_classical):,}")


def format_instruction(row: dict) -> dict:
    return {
        "prompt": (
            f"اكتب قصيدة عربية فصيحة على بحر {row['meter_name']} "
            f"بأسلوب العصر {row['era_name']} بعنوان «{row['title']}»:"
        ),
        "completion": row["body"].replace("\t", " — "),
    }


sample = format_instruction(vocalized_classical[0])
print("\nSample training pair:\n", sample["prompt"], "\n", sample["completion"][:240])
