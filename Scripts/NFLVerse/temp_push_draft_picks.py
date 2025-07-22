#!/usr/bin/env python3
"""
One-off script to upsert only draft_picks.csv into Supabase.
"""

import os
import pandas as pd
import numpy as np
from supabase import create_client
from dotenv import load_dotenv


def main():
    # Load SUPABASE_URL and SUPABASE_KEY from .env
    load_dotenv()
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("❌ Missing SUPABASE_URL or SUPABASE_KEY in environment")
        return

    # Initialize Supabase client
    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    # Locate draft_picks.csv
    csv_path = os.path.join(os.getcwd(), "data", "NFLVerse", "draft_picks.csv")
    if not os.path.isfile(csv_path):
        print(f"❌ File not found: {csv_path}")
        return

    # Read CSV, keeping all columns as strings to preserve stability
    df = pd.read_csv(csv_path, dtype=str)

    # Coerce integer-like floats to integers for BIGINT columns (if any slipped through)
    for col in df.columns:
        if df[col].dtype == "float64" and df[col].dropna().apply(float.is_integer).all():
            df[col] = df[col].astype("Int64")

    # Replace pandas NA / NaN / Inf so JSON serializer doesn’t choke
    df = df.replace({
        pd.NA: None,
        np.nan: None,
        np.inf: None,
        -np.inf: None,
    })

    # Prepare records and chunk
    records = df.to_dict("records")
    total = len(records)
    CHUNK_SIZE = 1000

    print(f"▶️ Upserting {total} rows into draft_picks (conflict on id) …")

    # Upsert in chunks
    for start in range(0, total, CHUNK_SIZE):
        chunk = records[start : start + CHUNK_SIZE]
        end = min(start + CHUNK_SIZE, total)
        client.table("draft_picks").upsert(chunk, on_conflict="id").execute()
        print(f"   • Uploaded {end}/{total}")

    print("✅ draft_picks upload complete")


if __name__ == "__main__":
    main() 