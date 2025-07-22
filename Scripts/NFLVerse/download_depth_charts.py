#!/usr/bin/env python3
import os
import sys
SCRIPT_DIR = os.path.dirname(__file__)
sys.path.append(SCRIPT_DIR)

import pandas as pd
import logging
from download_NFLVerse_data import ensure_data_directory, download_depth_charts, DATA_DIR

def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    ensure_data_directory()
    download_depth_charts()

    # guard-rail dedupe
    csv_path = os.path.join(DATA_DIR, "depth_charts.csv")
    df = pd.read_csv(csv_path)
    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")
    after = len(df)
    logging.info(f"Depth charts CSV deduped → {after} rows (removed {before - after})")
    df.to_csv(csv_path, index=False)

if __name__ == "__main__":
    main()