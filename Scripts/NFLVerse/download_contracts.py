#!/usr/bin/env python3
import os
import sys
import logging
import hashlib
import uuid
import pandas as pd

# so we can import download_data.py from the same folder
SCRIPT_DIR = os.path.dirname(__file__)
sys.path.append(SCRIPT_DIR)

from download_NFLVerse_data import ensure_data_directory, download_contracts, DATA_DIR

def generate_stable_uuid(row):
    """
    Build a stable UUID by MD5‐hashing the concatenation of every field
    (excluding 'id' itself). We sort the columns so the order is deterministic.
    """
    cols = sorted([c for c in row.index if c != "id"])
    # e.g. ["player=John Doe", "position=QB", ...]
    pieces = [f"{col}={row[col]}" for col in cols]
    raw = "|".join(pieces)
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()
    # feed the 32‐char MD5 hex into UUID
    return str(uuid.UUID(digest))

def main():
    logging.basicConfig(level=logging.INFO)
    ensure_data_directory()
    download_contracts()

    # 1) Read back the CSV
    csv_path = os.path.join(DATA_DIR, "contracts.csv")
    df = pd.read_csv(csv_path)

    # 2) Report before dedupe
    before = len(df)
    dupes = df["id"].duplicated().sum()
    logging.info(f"Before dedupe: {before} rows, {dupes} duplicate IDs")

    # 3) Drop all but the first of each ID
    df = df.drop_duplicates(subset=["id"], keep="first")

    # 4) Report after and write back
    after = len(df)
    logging.info(f"After dedupe:  {after} rows, removed {before - after} duplicates")
    df.to_csv(csv_path, index=False)

if __name__ == "__main__":
    main()
