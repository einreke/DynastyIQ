#!/usr/bin/env python3
"""
Test individual nfl_data_py functions to see which ones work
"""
import nfl_data_py as nfl
import pandas as pd
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DATA_DIR = 'data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

current_year = datetime.now().year

def test_function(func_name, *args, **kwargs):
    """Test a specific nfl_data_py function"""
    try:
        logger.info(f"Testing {func_name}...")
        func = getattr(nfl, func_name)
        result = func(*args, **kwargs)
        
        if isinstance(result, pd.DataFrame) and not result.empty:
            logger.info(f"✅ {func_name} SUCCESS - {len(result)} records")
            return result
        else:
            logger.warning(f"⚠️ {func_name} returned empty DataFrame")
            return None
    except Exception as e:
        logger.error(f"❌ {func_name} FAILED - {str(e)}")
        return None

# Test functions that were failing
logger.info("=== Testing Missing Core Functions ===")

# Test weekly_data with different year ranges
logger.info("Testing weekly_data with recent years...")
weekly_recent = test_function('import_weekly_data', [2020, 2021, 2022, 2023, 2024])
if weekly_recent is not None:
    weekly_recent.to_csv(os.path.join(DATA_DIR, 'weekly_stats.csv'), index=False)
    logger.info("Saved weekly_stats.csv")

# Test seasonal_data with recent years
logger.info("Testing seasonal_data with recent years...")
seasonal_recent = test_function('import_seasonal_data', [2020, 2021, 2022, 2023, 2024])
if seasonal_recent is not None:
    seasonal_recent.to_csv(os.path.join(DATA_DIR, 'season_stats.csv'), index=False)
    logger.info("Saved season_stats.csv")

# Test weekly_rosters with recent years
logger.info("Testing weekly_rosters with recent years...")
weekly_rosters_recent = test_function('import_weekly_rosters', [2020, 2021, 2022, 2023, 2024])
if weekly_rosters_recent is not None:
    weekly_rosters_recent.to_csv(os.path.join(DATA_DIR, 'rosters_weekly.csv'), index=False)
    logger.info("Saved rosters_weekly.csv")

# Test depth_charts with recent years
logger.info("Testing depth_charts with recent years...")
depth_recent = test_function('import_depth_charts', [2020, 2021, 2022, 2023, 2024])
if depth_recent is not None:
    depth_recent.to_csv(os.path.join(DATA_DIR, 'depth_charts.csv'), index=False)
    logger.info("Saved depth_charts.csv")

logger.info("=== Testing QBR Functions ===")

# Test QBR with 2006+ years
qbr_years = list(range(2006, current_year + 1))
logger.info(f"Testing QBR weekly with years: {qbr_years}")
qbr_weekly = test_function('import_qbr', qbr_years, level='nfl', frequency='weekly')
if qbr_weekly is not None:
    qbr_weekly.to_csv(os.path.join(DATA_DIR, 'qbr_weekly.csv'), index=False)
    logger.info("Saved qbr_weekly.csv")

logger.info(f"Testing QBR season with years: {qbr_years}")
qbr_season = test_function('import_qbr', qbr_years, level='nfl', frequency='season')
if qbr_season is not None:
    qbr_season.to_csv(os.path.join(DATA_DIR, 'qbr_season.csv'), index=False)
    logger.info("Saved qbr_season.csv")

logger.info("=== Testing Additional Functions ===")

# Test other available functions
logger.info("Testing contracts...")
contracts = test_function('import_contracts')
if contracts is not None:
    contracts.to_csv(os.path.join(DATA_DIR, 'contracts.csv'), index=False)
    logger.info("Saved contracts.csv")

logger.info("Testing snap_counts...")
snap_counts = test_function('import_snap_counts', [2020, 2021, 2022, 2023, 2024])
if snap_counts is not None:
    snap_counts.to_csv(os.path.join(DATA_DIR, 'snap_counts.csv'), index=False)
    logger.info("Saved snap_counts.csv")

logger.info("Testing players...")
players = test_function('import_players')
if players is not None:
    players.to_csv(os.path.join(DATA_DIR, 'players.csv'), index=False)
    logger.info("Saved players.csv")

logger.info("Testing ftn_data...")
ftn_data = test_function('import_ftn_data', [2020, 2021, 2022, 2023, 2024])
if ftn_data is not None:
    ftn_data.to_csv(os.path.join(DATA_DIR, 'ftn_data.csv'), index=False)
    logger.info("Saved ftn_data.csv")

logger.info("=== Summary ===")
logger.info("Check the data directory for any new CSV files that were successfully created.") 