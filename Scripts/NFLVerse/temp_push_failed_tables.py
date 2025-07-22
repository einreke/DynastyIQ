#!/usr/bin/env python3
"""
Temporary script: push only flagged tables for debugging errors.
"""
import os
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from supabase import create_client
from postgrest.exceptions import APIError

# Load environment
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Please set SUPABASE_URL and SUPABASE_KEY in .env")

client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Directory and chunk size
DATA_DIR = os.path.join("data", "NFLVerse")
CHUNK_SIZE = 1000

# Only the tables that failed
CSV_TABLE_MAP = {
    "contracts.csv":       "contracts",
    "win_totals.csv":      "win_totals",
    "rosters_season.csv":  "rosters_season",
    "qbr_weekly.csv":      "qbr_weekly",
    "qbr_season.csv":      "qbr_season",
}

NATURAL_KEYS = {
    "contracts":       "id",
    "win_totals":      "id",
    "rosters_season":  "id",
    "qbr_weekly":      "id",
    "qbr_season":      "id",
}


def upsert_csv(fn: str, table: str):
    csv_path = os.path.join(DATA_DIR, fn)
    print(f"Pushing {fn} → {table}")
    df = pd.read_csv(csv_path, dtype="string")
    df = df.replace({pd.NA: None, np.nan: None, np.inf: None, -np.inf: None})
    # before chunking:
    df = df.drop_duplicates(subset=["id"])
    records = df.to_dict(orient="records")
    total = len(records)

    for start in range(0, total, CHUNK_SIZE):
        chunk = records[start : start + CHUNK_SIZE]
        end = min(start + CHUNK_SIZE, total)
        try:
            client.table(table).upsert(chunk, on_conflict=NATURAL_KEYS[table]).execute()
            print(f"  upserted {start}-{end}/{total}")
        except APIError as e:
            print(f"  [ERROR] {table} chunk {start}-{end} failed: {e}")
            if chunk:
                print("    sample record:", chunk[0])
        except Exception as e:
            print(f"  [ERROR] unexpected error on {table} chunk {start}-{end}: {e}")

    print(f"Done with {table}\n")


def main():
    for fn, table in CSV_TABLE_MAP.items():
        path = os.path.join(DATA_DIR, fn)
        if os.path.exists(path):
            upsert_csv(fn, table)
        else:
            print(f"{fn} not found, skipping")


if __name__ == "__main__":
    main() 