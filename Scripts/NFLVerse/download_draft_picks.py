#!/usr/bin/env python3
"""
Download NFLverse draft‐picks data, create stable UUIDs, and dedupe.
"""

import os
import sys
import logging
import hashlib
import uuid
import pandas as pd

# so we can import helpers that live in the same folder
SCRIPT_DIR = os.path.dirname(__file__)
sys.path.append(SCRIPT_DIR)

from download_NFLVerse_data import (          # existing helper module
    ensure_data_directory,
    download_draft_data,                     # updated to use draft_data downloader
    DATA_DIR,
)

# --------------------------------------------------------------------------- #
# Helper – stable UUID built from EVERY column (except “id”) in sorted order
# --------------------------------------------------------------------------- #
def generate_stable_uuid(row: pd.Series) -> str:
    parts = [f"{col}={row[col]}" for col in sorted(c for c in row.index if c != "id")]
    md5_hex = hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()
    return str(uuid.UUID(md5_hex))

# --------------------------------------------------------------------------- #
# Main routine
# --------------------------------------------------------------------------- #
def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    ensure_data_directory()
    download_draft_data()                     # fetch fresh draft data (picks + values)

    csv_path = os.path.join(DATA_DIR, "draft_picks.csv")
    df = pd.read_csv(csv_path, dtype=str)     # read as text to keep hashes stable

    # Add / regenerate stable UUIDs
    if "id" not in df.columns:
        df.insert(0, "id", pd.NA)             # make sure the column exists

    missing = df["id"].isna().sum()
    if missing:
        logging.info(f"Generating UUIDs for {missing} rows with no id")
        df.loc[df["id"].isna(), "id"] = df[df["id"].isna()].apply(
            generate_stable_uuid, axis=1
        )

    # Dedupe on the new stable id
    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")
    logging.info(f"Draft picks deduped → {len(df)} rows (removed {before - len(df)})")

    df.to_csv(csv_path, index=False)
    logging.info("✅ draft_picks.csv written")

if __name__ == "__main__":
    main() 