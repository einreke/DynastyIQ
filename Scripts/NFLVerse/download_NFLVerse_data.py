#!/usr/bin/env python3
"""
NFLverse Data Download Script
Downloads all available NFLverse data and saves as CSV files
Updated to match exact data files list provided
"""

import nfl_data_py as nfl
import pandas as pd
import os
import logging
from datetime import datetime
import time
import hashlib
import uuid
import numpy as np
# import nflverse  # removed—use nfl_data_py instead

# Generic stable-UUID generator for any DataFrame row
def generate_generic_uuid(row):
    # build MD5 hash of all columns (excluding 'id') for uniqueness
    cols = sorted([c for c in row.index if c != 'id'])
    pieces = [f"{col}={row[col]}" for col in cols]
    raw = "|".join(pieces)
    digest = hashlib.md5(raw.encode('utf-8')).hexdigest()
    return str(uuid.UUID(digest))

# ---------------------------------------------------------------------------- #
# Helper – write any DataFrame with a stable “id” column, drop dups, and save
# ---------------------------------------------------------------------------- #
def save_df_with_uuid(df: pd.DataFrame, name: str) -> None:
    # clean NaN/Inf
    df = df.replace({np.nan: None, np.inf: None, -np.inf: None})
    # generate stable UUID
    df["id"] = df.apply(generate_generic_uuid, axis=1)
    # dedupe
    df = df.drop_duplicates(subset=["id"])
    # write
    path = os.path.join(DATA_DIR, f"{name}.csv")
    df.to_csv(path, index=False)
    logger.info(f"Saved {len(df)} {name} records to {path}")

# Data directory where all CSVs will be saved
DATA_DIR = os.path.join('data', 'NFLVerse')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def ensure_data_directory():
    """Create data directory if it doesn't exist"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        logger.info(f"Created data directory: {DATA_DIR}")

def generate_stable_uuid(row):
    # key fields: player, pos, team, year_signed, draft_year
    key = f"{row['player']}_{row['pos']}_{row['team']}_{row['year_signed']}_{row['draft_year']}"
    # MD5 produces 16 bytes, which we can cast directly into a UUID
    hash_bytes = hashlib.md5(key.encode("utf-8")).digest()
    return str(uuid.UUID(bytes=hash_bytes))

def download_combine_data():
    """Download combine data"""
    logger.info("Downloading combine data...")
    try:
        current_year = datetime.now().year
        combine_years = list(range(2000, current_year + 1))
        
        combine_df = nfl.import_combine_data(combine_years)
        if not combine_df.empty:
            file_path = os.path.join(DATA_DIR, 'combine.csv')
            combine_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(combine_df)} combine records to {file_path}")
        else:
            logger.warning("No combine data found")
            
    except Exception as e:
        logger.error(f"Error downloading combine data: {str(e)}")

def download_contracts():
    """Download contracts data"""
    logger.info("Downloading contracts data...")
    try:
        contracts_df = nfl.import_contracts()
        if not contracts_df.empty:
            # 1) debug‐log actual columns
            logger.info(f"Contracts columns: {contracts_df.columns.tolist()}")

            # 2) ensure every hash key col exists
            hash_columns = ["player", "pos", "team", "year_signed", "draft_year"]
            for col in hash_columns:
                if col not in contracts_df.columns:
                    contracts_df[col] = ""

            # 3) fill nulls & generate UUID
            contracts_df[hash_columns] = contracts_df[hash_columns].fillna("")
            contracts_df["id"] = contracts_df.apply(generate_stable_uuid, axis=1)
            # drop duplicate IDs to avoid ON CONFLICT duplicate errors
            contracts_df = contracts_df.drop_duplicates(subset=["id"])
            file_path = os.path.join(DATA_DIR, 'contracts.csv')
            contracts_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(contracts_df)} contract records to {file_path}")
        else:
            logger.warning("No contracts data found")
            
    except Exception as e:
        logger.error(f"Error downloading contracts data: {str(e)}")

def download_depth_charts():
    """
    Download depth_charts via nfl_data_py, assign stable UUIDs, drop dups, and write CSV.
    """
    # fetch depth charts for all seasons via nfl_data_py, skipping missing years
    current_year = datetime.now().year
    depth_years  = list(range(2001, current_year + 1))
    dfs = []
    for year in depth_years:
        try:
            df_year = nfl.import_depth_charts([year])
            if not df_year.empty:
                dfs.append(df_year)
        except Exception as e:
            logger.warning(f"Depth charts for {year} not found: {e}")
    # combine all years' data
    if dfs:
        df = pd.concat(dfs, ignore_index=True)
    else:
        df = pd.DataFrame()
    # clean NaN / Inf for JSON compliance
    df = df.replace({np.nan: None, np.inf: None, -np.inf: None})
    # generate stable UUID on every row using all columns as key
    df["id"] = df.apply(generate_generic_uuid, axis=1)
    # drop any exact-duplicate rows
    df = df.drop_duplicates(subset=["id"])
    # write out the CSV
    df.to_csv(os.path.join(DATA_DIR, "depth_charts.csv"), index=False)

def download_draft_data():
    """Download draft data"""
    logger.info("Downloading draft data...")
    try:
        current_year = datetime.now().year
        all_years = list(range(1999, current_year + 1))
        
        # Draft picks
        draft_picks_df = nfl.import_draft_picks(all_years)
        if not draft_picks_df.empty:
            save_df_with_uuid(draft_picks_df, 'draft_picks')
        
        # Draft values
        draft_values_df = nfl.import_draft_values()
        if not draft_values_df.empty:
            save_df_with_uuid(draft_values_df, 'draft_values')
            
    except Exception as e:
        logger.error(f"Error downloading draft data: {str(e)}")

# ---------------------------------------------------------------------------- #
# FTN – available 2022+
# ---------------------------------------------------------------------------- #
def download_ftn_data():
    """Download FTN data…"""
    # only years FTN is supported
    years = list(range(2022, datetime.now().year + 1))
    try:
        ftn_df = nfl.import_ftn_data(years)
    except Exception as e:
        logger.error(f"FTN import error: {e}")
        ftn_df = pd.DataFrame()
    save_df_with_uuid(ftn_df, 'ftn_data')


# ---------------------------------------------------------------------------- #
# QBR – split weekly vs season, available 2006+
# ---------------------------------------------------------------------------- #
def download_qbr_data():
    """Download QBR data…"""
    years = list(range(2006, datetime.now().year + 1))
    # weekly
    try:
        weekly_df = nfl.import_qbr(years, level='nfl', frequency='weekly')
    except Exception as e:
        logger.error(f"QBR weekly import error: {e}")
        weekly_df = pd.DataFrame()
    save_df_with_uuid(weekly_df, 'qbr_weekly')
    # season
    try:
        season_df = nfl.import_qbr(years, level='nfl', frequency='season')
    except Exception as e:
        logger.error(f"QBR season import error: {e}")
        season_df = pd.DataFrame()
    save_df_with_uuid(season_df, 'qbr_season')


# ---------------------------------------------------------------------------- #
# Rosters – split seasonal vs weekly
# ---------------------------------------------------------------------------- #
def download_rosters():
    """Download roster data…"""
    years = list(range(1999, datetime.now().year + 1))
    # season
    try:
        season_df = nfl.import_seasonal_rosters(years)
    except Exception as e:
        logger.error(f"Seasonal rosters import error: {e}")
        season_df = pd.DataFrame()
    save_df_with_uuid(season_df, 'rosters_season')
    # weekly
    try:
        weekly_df = nfl.import_weekly_rosters(years)
    except Exception as e:
        logger.error(f"Weekly rosters import error: {e}")
        weekly_df = pd.DataFrame()
    save_df_with_uuid(weekly_df, 'rosters_weekly')


# ---------------------------------------------------------------------------- #
# Season stats
# ---------------------------------------------------------------------------- #
def download_season_stats():
    """Download season player stats…"""
    years = list(range(1999, datetime.now().year + 1))
    try:
        season_df = nfl.import_seasonal_data(years)
    except Exception as e:
        logger.error(f"Season stats import error: {e}")
        season_df = pd.DataFrame()
    save_df_with_uuid(season_df, 'season_stats')


# ---------------------------------------------------------------------------- #
# Snap counts
# ---------------------------------------------------------------------------- #
def download_snap_counts():
    """Download snap counts data…"""
    years = list(range(2020, datetime.now().year + 1))
    try:
        snap_df = nfl.import_snap_counts(years)
    except Exception as e:
        logger.error(f"Snap counts import error: {e}")
        snap_df = pd.DataFrame()
    save_df_with_uuid(snap_df, 'snap_counts')


# ---------------------------------------------------------------------------- #
# Weekly stats
# ---------------------------------------------------------------------------- #
def download_weekly_stats():
    """Download weekly player stats…"""
    years = list(range(1999, datetime.now().year + 1))
    try:
        weekly_df = nfl.import_weekly_data(years)
    except Exception as e:
        logger.error(f"Weekly stats import error: {e}")
        weekly_df = pd.DataFrame()
    save_df_with_uuid(weekly_df, 'weekly_stats')

# ---------------------------------------------------------------------------- #
# Teams – single file
# ---------------------------------------------------------------------------- #
def download_team_info():
    """Download team information"""
    logger.info("Downloading team information…")
    try:
        team_info_df = nfl.import_team_desc()
    except Exception as e:
        logger.error(f"Team info import error: {e}")
        team_info_df = pd.DataFrame()
    save_df_with_uuid(team_info_df, 'teams')


def download_win_totals():
    """Download win totals data"""
    logger.info("Downloading win totals data...")
    try:
        current_year = datetime.now().year
        all_years = list(range(1999, current_year + 1))
        
        win_totals_df = nfl.import_win_totals(all_years)
        if not win_totals_df.empty:
            save_df_with_uuid(win_totals_df, 'win_totals')
        else:
            logger.warning("No win totals data found")
            
    except Exception as e:
        logger.error(f"Error downloading win totals data: {str(e)}")

def download_ngs_data():
    """Download NextGen Stats data"""
    logger.info("Downloading NextGen Stats data...")
    try:
        current_year = datetime.now().year
        ngs_years = list(range(2016, current_year + 1))
        
        # Combined files
        ngs_pass_df = nfl.import_ngs_data('passing', ngs_years)
        if not ngs_pass_df.empty:
            file_path = os.path.join(DATA_DIR, 'ngs_passing.csv')
            ngs_pass_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(ngs_pass_df)} NGS passing records to {file_path}")
        
        ngs_rush_df = nfl.import_ngs_data('rushing', ngs_years)
        if not ngs_rush_df.empty:
            file_path = os.path.join(DATA_DIR, 'ngs_rushing.csv')
            ngs_rush_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(ngs_rush_df)} NGS rushing records to {file_path}")
        
        ngs_recv_df = nfl.import_ngs_data('receiving', ngs_years)
        if not ngs_recv_df.empty:
            file_path = os.path.join(DATA_DIR, 'ngs_receiving.csv')
            ngs_recv_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(ngs_recv_df)} NGS receiving records to {file_path}")
            
        # Individual year files
        for year in ngs_years:
            try:
                # NGS Passing by year
                ngs_pass_year_df = nfl.import_ngs_data('passing', [year])
                if not ngs_pass_year_df.empty:
                    file_path = os.path.join(DATA_DIR, f'ngs_passing_{year}.csv')
                    ngs_pass_year_df.to_csv(file_path, index=False)
                    logger.info(f"Saved {len(ngs_pass_year_df)} NGS passing records for {year}")
                
                # NGS Receiving by year
                ngs_recv_year_df = nfl.import_ngs_data('receiving', [year])
                if not ngs_recv_year_df.empty:
                    file_path = os.path.join(DATA_DIR, f'ngs_receiving_{year}.csv')
                    ngs_recv_year_df.to_csv(file_path, index=False)
                    logger.info(f"Saved {len(ngs_recv_year_df)} NGS receiving records for {year}")
                
                # NGS Rushing by year
                ngs_rush_year_df = nfl.import_ngs_data('rushing', [year])
                if not ngs_rush_year_df.empty:
                    file_path = os.path.join(DATA_DIR, f'ngs_rushing_{year}.csv')
                    ngs_rush_year_df.to_csv(file_path, index=False)
                    logger.info(f"Saved {len(ngs_rush_year_df)} NGS rushing records for {year}")
                    
                # Small delay to be respectful to the API
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error downloading NGS data for {year}: {str(e)}")
                continue
            
    except Exception as e:
        logger.error(f"Error downloading NGS data: {str(e)}")

def download_officials():
    """Download officials data"""
    logger.info("Downloading officials data...")
    try:
        current_year = datetime.now().year
        all_years = list(range(1999, current_year + 1))
        
        officials_df = nfl.import_officials(all_years)
        if not officials_df.empty:
            file_path = os.path.join(DATA_DIR, 'officials.csv')
            officials_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(officials_df)} officials records to {file_path}")
        else:
            logger.warning("No officials data found")
            
    except Exception as e:
        logger.error(f"Error downloading officials data: {str(e)}")

def download_play_by_play():
    """Download play-by-play data for all years"""
    logger.info("Starting play-by-play data download...")
    
    current_year = datetime.now().year
    for year in range(1999, current_year + 1):
        try:
            logger.info(f"Downloading play-by-play for {year}...")
            pbp_df = nfl.import_pbp_data([year])
            
            if not pbp_df.empty:
                file_path = os.path.join(DATA_DIR, f'pbp_{year}.csv')
                pbp_df.to_csv(file_path, index=False)
                logger.info(f"Saved {len(pbp_df)} plays for {year} to {file_path}")
            else:
                logger.warning(f"No play-by-play data found for {year}")
                
            # Small delay to be respectful to the API
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"Error downloading play-by-play for {year}: {str(e)}")
            continue

def download_pfr_advanced():
    """Download Pro Football Reference advanced stats"""
    logger.info("Downloading PFR advanced stats...")
    try:
        current_year = datetime.now().year
        pfr_years = list(range(2018, current_year + 1))
        
        pfr_pass_season_df = nfl.import_seasonal_pfr('pass', pfr_years)
        if not pfr_pass_season_df.empty:
            file_path = os.path.join(DATA_DIR, 'pfr_passing.csv')
            pfr_pass_season_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(pfr_pass_season_df)} PFR passing records to {file_path}")
        
        pfr_rush_season_df = nfl.import_seasonal_pfr('rush', pfr_years)
        if not pfr_rush_season_df.empty:
            file_path = os.path.join(DATA_DIR, 'pfr_rushing.csv')
            pfr_rush_season_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(pfr_rush_season_df)} PFR rushing records to {file_path}")
        
        pfr_rec_season_df = nfl.import_seasonal_pfr('rec', pfr_years)
        if not pfr_rec_season_df.empty:
            file_path = os.path.join(DATA_DIR, 'pfr_receiving.csv')
            pfr_rec_season_df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(pfr_rec_season_df)} PFR receiving records to {file_path}")
        
    except Exception as e:
        logger.error(f"Error downloading PFR advanced stats: {str(e)}")

def download_players():
    """Download players data"""
    logger.info("Downloading players data...")
    try:
        players_df = nfl.import_players()
        if not players_df.empty:
            save_df_with_uuid(players_df, 'players')
        else:
            logger.warning("No players data found")
            
    except Exception as e:
        logger.error(f"Error downloading players data: {str(e)}")

def download_player_ids():
    """Download player ID mappings"""
    logger.info("Downloading player ID mappings...")
    try:
        ids_df = nfl.import_ids()
        if not ids_df.empty:
            save_df_with_uuid(ids_df, 'player_ids')
        else:
            logger.warning("No player ID data found")
            
    except Exception as e:
        logger.error(f"Error downloading player IDs: {str(e)}")

def download_schedules():
    """Download schedule data"""
    logger.info("Downloading schedule data...")
    try:
        current_year = datetime.now().year
        all_years = list(range(1999, current_year + 1))
        
        schedules_df = nfl.import_schedules(all_years)
        if not schedules_df.empty:
            save_df_with_uuid(schedules_df, 'schedules')
        else:
            logger.warning("No schedule data found")
            
    except Exception as e:
        logger.error(f"Error downloading schedule data: {str(e)}")

def download_scoring_lines():
    """Download scoring lines data"""
    logger.info("Downloading scoring lines data...")
    try:
        current_year = datetime.now().year
        all_years = list(range(1999, current_year + 1))
        
        scoring_df = nfl.import_sc_lines(all_years)
        if not scoring_df.empty:
            save_df_with_uuid(scoring_df, 'scoring_lines')
        else:
            logger.warning("No scoring lines data found")
            
    except Exception as e:
        logger.error(f"Error downloading scoring lines data: {str(e)}")

def main():
    """Main function to download all NFLverse data matching the data files list"""
    start_time = datetime.now()
    logger.info("Starting comprehensive NFLverse data download...")
    
    # Ensure data directory exists
    ensure_data_directory()
    
    # Download all datasets, isolating errors per-function
    download_funcs = [
        download_combine_data,
        download_contracts,
        download_depth_charts,
        download_draft_data,
        download_ftn_data,
        download_officials,
        download_pfr_advanced,
        download_players,
        download_player_ids,
        download_qbr_data,
        download_rosters,
        download_schedules,
        download_scoring_lines,
        download_season_stats,
        download_snap_counts,
        download_team_info,
        download_weekly_stats,
        download_win_totals,
    ]

    for fn in download_funcs:
        try:
            fn()
        except Exception as e:
            logger.error(f"{fn.__name__} failed: {e}", exc_info=True)

    # Multi-file datasets
    for fn in [download_ngs_data, download_play_by_play]:
        try:
            fn()
        except Exception as e:
            logger.error(f"{fn.__name__} failed: {e}", exc_info=True)

    end_time = datetime.now()
    duration = end_time - start_time
    logger.info(f"Data download completed in {duration}")

    # List all downloaded files
    files = os.listdir(DATA_DIR)
    logger.info(f"Downloaded {len(files)} files:")
    for file in sorted(files):
        file_path = os.path.join(DATA_DIR, file)
        if os.path.isfile(file_path):
            size = os.path.getsize(file_path)
            logger.info(f"  {file} ({size:,} bytes)")

if __name__ == "__main__":
    main() 