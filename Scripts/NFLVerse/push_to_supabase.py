#!/usr/bin/env python3
"""
Bulk upsert CSVs into Supabase tables
"""
import os
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client
import numpy as np
from postgrest.exceptions import APIError
from tqdm import tqdm

# Load SUPABASE_URL and SUPABASE_KEY from a local `.env` file
load_dotenv()
import os
print("CWD:", os.getcwd())
print(".env exists?", os.path.exists(".env"))
print("SUPABASE_URL:", os.getenv("SUPABASE_URL"))
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Please set SUPABASE_URL and SUPABASE_KEY in .env")

# Initialize Supabase client
sb = create_client(SUPABASE_URL, SUPABASE_KEY)

# Map each CSV filename in data/ to its Supabase table
# This map is for files with static names. Dynamic names (pbp, ngs) are handled in main()
CSV_TABLE_MAP = {
    "combine.csv":           "combine",
    "draft_picks.csv":       "draft_picks",
    "draft_values.csv":      "draft_values",
    "pfr_passing.csv":       "pfr_passing",
    "pfr_rushing.csv":       "pfr_rushing",
    "pfr_receiving.csv":     "pfr_receiving",
    "player_ids.csv":        "player_ids",
    "rosters_season.csv":    "rosters_season",
    "schedules.csv":         "schedules",
    "teams.csv":             "teams",
    "weekly_stats.csv":      "weekly_stats",
    "season_stats.csv":      "season_stats",
    "rosters_weekly.csv":    "rosters_weekly",
    "depth_charts.csv":      "depth_charts",
    "win_totals.csv":        "win_totals",
    "scoring_lines.csv":     "scoring_lines",
    "officials.csv":         "officials",
    "qbr_weekly.csv":        "qbr_weekly",
    "qbr_season.csv":        "qbr_season",
    "contracts.csv":         "contracts",
    "snap_counts.csv":       "snap_counts",
    "players.csv":           "players",
    "ftn_data.csv":          "ftn_values",  # Corrected based on your schema
    # The consolidated ngs files can also be mapped here if you use them
    "ngs_passing.csv":       "ngs_passing",
    "ngs_receiving.csv":     "ngs_receiving",
    "ngs_rushing.csv":       "ngs_rushing",
}

# For tables where you provided a composite natural key, we'll upsert on that
NATURAL_KEYS = {
    # use a comma–separated string here, not a Python list
    "combine":       "season,player_name,pos,school",
    "ngs_passing":   "season,week,player_display_name",
    "ngs_receiving": "season,week,player_display_name",
    "ngs_rushing":   "season,week,player_display_name",
    "officials":     "game_id,name",
    "pfr_passing":   "season,pfr_id",
    "pfr_rushing":   "season,pfr_id",
    "pfr_receiving": "season,pfr_id",
    "pbp_data":      "game_id,play_id",

    # All tables with stable UUIDs now use 'id' as the primary key
    "draft_values":    "id",
    "draft_picks":     "id",
    "contracts":       "id",
    "depth_charts":    "id",
    "rosters_season":  "id",
    "win_totals":      "id",
    "qbr_weekly":      "id",
    "qbr_season":      "id",
    "player_ids":      "id",
    "players":         "id",
    "ftn_data":        "id",
    "schedules":       "id",
    "teams":           "id",
    "weekly_stats":    "id",
    "season_stats":    "id",
    "rosters_weekly":  "id",
    "scoring_lines":   "id",
    "snap_counts":     "id",
}

CHUNK_SIZE = 1000  # adjust down if you hit rate limits
DATA_DIR = os.path.join("data", "NFLVerse")

def upsert_csv(fn: str, table: str):
    csv_path = os.path.join(DATA_DIR, fn)
    df = pd.read_csv(csv_path, low_memory=False)

    # Drop duplicates on 'id' if the column exists to prevent chunk errors
    if "id" in df.columns:
        df.drop_duplicates(subset=["id"], keep="first", inplace=True)
        
    # Replace infinite values so they don't cause errors in the next step
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    records = df.to_dict(orient="records")

    # This is a more surgical fix for the 'bigint' errors. My previous fix
    # was too aggressive and corrupted valid float data like EPA. This new
    # loop correctly handles the three cases for a float value:
    for rec in records:
        for key, value in rec.items():
            if isinstance(value, float):
                # 1. It's a NaN (null) value, which should be None for the DB.
                if pd.isna(value):
                    rec[key] = None
                # 2. It's a whole number (e.g., 123.0) that can be an integer.
                elif value.is_integer():
                    rec[key] = int(value)
                # 3. It's a true float (e.g., -0.75 EPA), so we leave it alone.

    total = len(records)
    print(f"  Preparing to upsert {total} rows.")

    for start in tqdm(range(0, total, CHUNK_SIZE), desc=f"  Upserting", leave=False):
        chunk = records[start : start + CHUNK_SIZE]
        end = min(start + CHUNK_SIZE, total)
        try:
            if table in NATURAL_KEYS:
                sb.table(table) \
                    .upsert(chunk, on_conflict=NATURAL_KEYS[table]) \
                    .execute()
            else:
                sb.table(table) \
                    .upsert(chunk) \
                    .execute()
        except APIError as e:
            print(f"\n[ERROR] {table} chunk {start}-{end} failed: {e}")
            # continue to next chunk
        except Exception as e:
            print(f"\n[ERROR] {table} unexpected error on chunk {start}-{end}: {e}")

    print(f"  Upsert complete.")


def main():
    """
    Scans the data directory, determines the target table for each CSV,
    and upserts the data. Handles both static and dynamic filenames.
    """
    print("--- Scanning for files to process ---")
    files_to_process = sorted(os.listdir(DATA_DIR))
    
    for filename in files_to_process:
        if not filename.endswith(".csv"):
            continue

        table = None
        # Handle dynamic filenames first
        if filename.startswith("pbp_"):
            table = "pbp_data"
        elif filename.startswith("ngs_passing"):
            table = "ngs_passing"
        elif filename.startswith("ngs_receiving"):
            table = "ngs_receiving"
        elif filename.startswith("ngs_rushing"):
            table = "ngs_rushing"
        else:
            # Fallback to the static map for all other files
            table = CSV_TABLE_MAP.get(filename)
        
        if table:
            path = os.path.join(DATA_DIR, filename)
            if os.path.exists(path):
                print(f"→ {filename} → {table}")
                try:
                    upsert_csv(filename, table)
                except APIError as e:
                    print(f"[ERROR] table {table} ({filename}) upsert failed: {e}")
                except Exception as e:
                    print(f"[ERROR] unexpected error pushing {filename}: {e}")
        else:
            print(f"⚠️  No table mapping for {filename}, skipping")


if __name__ == "__main__":
    main()