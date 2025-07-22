#!/usr/bin/env python3
# Download NFLverse Draft values data, create stable UUIDs, and dedupe.

import os
import sys
import logging
import hashlib
import uuid
import pandas as pd

SCRIPT_DIR = os.path.dirname(__file__)
sys.path.append(SCRIPT_DIR)

from download_NFLVerse_data import ensure_data_directory, download_draft_data, DATA_DIR

def generate_stable_uuid(row):
    parts = [f"{col}={row[col]}" for col in sorted(c for c in row.index if c != 'id')]
    md5_hex = hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()
    return str(uuid.UUID(md5_hex))

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    ensure_data_directory()
    # This will download both draft_picks.csv and draft_values.csv
    download_draft_data()

    csv_path = os.path.join(DATA_DIR, "draft_values.csv")
    df = pd.read_csv(csv_path, dtype=str)

    if "id" not in df.columns:
        df.insert(0, "id", pd.NA)

    missing = df["id"].isna().sum()
    if missing:
        logging.info(f"Generating UUIDs for {missing} rows with no id")
        df.loc[df["id"].isna(), "id"] = df[df["id"].isna()].apply(generate_stable_uuid, axis=1)

    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")
    logging.info(f"Draft values deduped → {len(df)} rows (removed {before - len(df)})")

    df.to_csv(csv_path, index=False)
    logging.info("✅ draft_values.csv written")

if __name__ == "__main__":
    main() 