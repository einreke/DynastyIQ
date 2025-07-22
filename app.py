from flask import Flask, jsonify, request
import pandas as pd
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Data directory
DATA_DIR = 'data/NFLVerse'

@app.route('/')
def home():
    """Home endpoint with API information"""
    return jsonify({
        "message": "NFLverse API",
        "version": "1.0.0",
        "description": "Comprehensive NFLverse data API",
        "endpoints": {
            # Core NFL data
            "play_by_play": "/pbp/<year>",
            "schedules": "/schedules/<year>",
            "teams": "/teams",
            
            # Player data
            "players": "/players",
            "player_ids": "/player_ids",
            "rosters_season": "/rosters/season/<year>",
            "rosters_weekly": "/rosters/weekly/<year>",
            
            # Stats data
            "weekly_stats": "/weekly_stats/<year>",
            "season_stats": "/season_stats/<year>",
            
            # Draft and combine
            "draft_picks": "/draft_picks/<year>",
            "draft_values": "/draft_values",
            "combine": "/combine/<year>",
            
            # Team organization
            "depth_charts": "/depth_charts/<year>",
            "snap_counts": "/snap_counts/<year>",
            "contracts": "/contracts",
            
            # Officials and scoring
            "officials": "/officials/<year>",
            "scoring_lines": "/scoring_lines/<year>",
            "win_totals": "/win_totals/<year>",
            
            # Advanced stats
            "qbr_weekly": "/qbr/weekly/<year>",
            "qbr_season": "/qbr/season/<year>",
            
            # Pro Football Reference
            "pfr_passing": "/pfr/passing/<year>",
            "pfr_rushing": "/pfr/rushing/<year>",
            "pfr_receiving": "/pfr/receiving/<year>",
            
            # NextGen Stats
            "ngs_passing": "/ngs/passing/<year>",
            "ngs_rushing": "/ngs/rushing/<year>",
            "ngs_receiving": "/ngs/receiving/<year>",
            
            # Special data
            "ftn_data": "/ftn_data/<year>",
            
            # Health check
            "health": "/health"
        }
    })

@app.route('/pbp/<season>')
def get_pbp(season):
    """Get play-by-play data for a specific season"""
    year = int(season)
    file_path = os.path.join(DATA_DIR, f'pbp_{year}.csv')
    
    if not os.path.exists(file_path):
        return jsonify({"error": f"No play-by-play data found for {year}"}), 404
    
    # Add pagination support
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 1000, type=int)
    
    # Read the entire CSV
    df = pd.read_csv(file_path, low_memory=False)
    
    # Calculate start and end indices
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    
    # Slice the dataframe
    if start_idx >= len(df):
        return jsonify([])  # No more data
    
    data = df.iloc[start_idx:end_idx].to_dict(orient='records')
    return jsonify({
        "year": year,
        "page": page,
        "per_page": per_page,
        "total_plays": len(df),
        "plays_on_page": len(data),
        "data": data
    })

@app.route('/schedules/<int:year>')
def get_schedules(year):
    """Get schedule data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'schedules.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Schedule data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No schedule found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_games": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading schedule for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load schedule for year {year}"}), 500

@app.route('/teams')
def get_teams():
    """Get team information (static data)"""
    try:
        file_path = os.path.join(DATA_DIR, 'teams.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Team data not found"}), 404
        
        df = pd.read_csv(file_path)
        data = df.to_dict(orient='records')
        return jsonify({
            "total_teams": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading team data: {str(e)}")
        return jsonify({"error": "Failed to load team data"}), 500

@app.route('/players')
def get_players():
    """Get players data (static data)"""
    try:
        file_path = os.path.join(DATA_DIR, 'players.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Players data not found"}), 404
        
        df = pd.read_csv(file_path)
        data = df.to_dict(orient='records')
        return jsonify({
            "total_players": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading players data: {str(e)}")
        return jsonify({"error": "Failed to load players data"}), 500

@app.route('/player_ids')
def get_player_ids():
    """Get player ID mappings (static data)"""
    try:
        file_path = os.path.join(DATA_DIR, 'player_ids.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Player IDs data not found"}), 404
        
        df = pd.read_csv(file_path)
        data = df.to_dict(orient='records')
        return jsonify({
            "total_players": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading player IDs: {str(e)}")
        return jsonify({"error": "Failed to load player IDs data"}), 500

@app.route('/rosters/season/<int:year>')
def get_season_roster(year):
    """Get season roster data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'rosters_season.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Season roster data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No roster data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_players": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading season roster for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load roster data for year {year}"}), 500

@app.route('/rosters/weekly/<int:year>')
def get_weekly_roster(year):
    """Get weekly roster data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'rosters_weekly.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Weekly roster data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No weekly roster data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading weekly roster for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load weekly roster data for year {year}"}), 500

@app.route('/weekly_stats/<int:year>')
def get_weekly_stats(year):
    """Get weekly player stats for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'weekly_stats.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Weekly stats data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No weekly stats found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading weekly stats for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load weekly stats for year {year}"}), 500

@app.route('/season_stats/<int:year>')
def get_season_stats(year):
    """Get season player stats for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'season_stats.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Season stats data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No season stats found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading season stats for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load season stats for year {year}"}), 500

@app.route('/draft_picks/<int:year>')
def get_draft_picks(year):
    """Get draft picks for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'draft_picks.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Draft picks data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No draft picks found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_picks": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading draft picks for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load draft picks for year {year}"}), 500

@app.route('/draft_values')
def get_draft_values():
    """Get draft values (static data)"""
    try:
        file_path = os.path.join(DATA_DIR, 'draft_values.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Draft values data not found"}), 404
        
        df = pd.read_csv(file_path)
        data = df.to_dict(orient='records')
        return jsonify({
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading draft values: {str(e)}")
        return jsonify({"error": "Failed to load draft values data"}), 500

@app.route('/combine/<int:year>')
def get_combine(year):
    """Get combine data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'combine.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Combine data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No combine data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_participants": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading combine data for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load combine data for year {year}"}), 500

@app.route('/depth_charts/<int:year>')
def get_depth_charts(year):
    """Get depth chart data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'depth_charts.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Depth chart data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No depth chart data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading depth chart for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load depth chart for year {year}"}), 500

@app.route('/snap_counts/<int:year>')
def get_snap_counts(year):
    """Get snap counts data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'snap_counts.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Snap counts data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No snap counts data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading snap counts for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load snap counts for year {year}"}), 500

@app.route('/contracts')
def get_contracts():
    """Get contracts data (static data)"""
    try:
        file_path = os.path.join(DATA_DIR, 'contracts.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Contracts data not found"}), 404
        
        df = pd.read_csv(file_path)
        data = df.to_dict(orient='records')
        return jsonify({
            "total_contracts": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading contracts data: {str(e)}")
        return jsonify({"error": "Failed to load contracts data"}), 500

@app.route('/officials/<int:year>')
def get_officials(year):
    """Get officials data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'officials.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Officials data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No officials data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading officials for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load officials for year {year}"}), 500

@app.route('/scoring_lines/<int:year>')
def get_scoring_lines(year):
    """Get scoring lines data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'scoring_lines.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Scoring lines data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No scoring lines data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading scoring lines for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load scoring lines for year {year}"}), 500

@app.route('/win_totals/<int:year>')
def get_win_totals(year):
    """Get win totals data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'win_totals.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "Win totals data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No win totals data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading win totals for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load win totals for year {year}"}), 500

@app.route('/qbr/weekly/<int:year>')
def get_qbr_weekly(year):
    """Get weekly QBR data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'qbr_weekly.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "QBR weekly data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No QBR weekly data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading QBR weekly for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load QBR weekly for year {year}"}), 500

@app.route('/qbr/season/<int:year>')
def get_qbr_season(year):
    """Get season QBR data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'qbr_season.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "QBR season data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No QBR season data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
    return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading QBR season for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load QBR season for year {year}"}), 500

@app.route('/pfr/passing/<int:year>')
def get_pfr_passing(year):
    """Get Pro Football Reference passing data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'pfr_passing.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "PFR passing data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No PFR passing data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading PFR passing for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load PFR passing for year {year}"}), 500

@app.route('/pfr/rushing/<int:year>')
def get_pfr_rushing(year):
    """Get Pro Football Reference rushing data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'pfr_rushing.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "PFR rushing data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No PFR rushing data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading PFR rushing for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load PFR rushing for year {year}"}), 500

@app.route('/pfr/receiving/<int:year>')
def get_pfr_receiving(year):
    """Get Pro Football Reference receiving data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'pfr_receiving.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "PFR receiving data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No PFR receiving data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading PFR receiving for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load PFR receiving for year {year}"}), 500

@app.route('/ngs/passing/<int:year>')
def get_ngs_passing(year):
    """Get NextGen Stats passing data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'ngs_passing.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "NGS passing data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No NGS passing data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading NGS passing for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load NGS passing for year {year}"}), 500

@app.route('/ngs/rushing/<int:year>')
def get_ngs_rushing(year):
    """Get NextGen Stats rushing data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'ngs_rushing.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "NGS rushing data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No NGS rushing data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading NGS rushing for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load NGS rushing for year {year}"}), 500

@app.route('/ngs/receiving/<int:year>')
def get_ngs_receiving(year):
    """Get NextGen Stats receiving data for a specific year"""
    try:
    file_path = os.path.join(DATA_DIR, 'ngs_receiving.csv')
    if not os.path.exists(file_path):
        return jsonify({"error": "NGS receiving data not found"}), 404
        
        df = pd.read_csv(file_path)
        year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No NGS receiving data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading NGS receiving for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load NGS receiving for year {year}"}), 500

@app.route('/ftn_data/<int:year>')
def get_ftn_data(year):
    """Get FTN data for a specific year"""
    try:
        file_path = os.path.join(DATA_DIR, 'ftn_data.csv')
        if not os.path.exists(file_path):
            return jsonify({"error": "FTN data not found"}), 404
        
    df = pd.read_csv(file_path)
    year_df = df[df['season'] == year]
        
        if year_df.empty:
            return jsonify({"error": f"No FTN data found for year {year}"}), 404
        
        data = year_df.to_dict(orient='records')
        return jsonify({
            "year": year,
            "total_entries": len(data),
            "data": data
        })
        
    except Exception as e:
        logger.error(f"Error loading FTN data for {year}: {str(e)}")
        return jsonify({"error": f"Failed to load FTN data for year {year}"}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_directory": DATA_DIR,
        "data_files": sorted([f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]) if os.path.exists(DATA_DIR) else [],
        "total_csv_files": len([f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]) if os.path.exists(DATA_DIR) else 0
    })

if __name__ == '__main__':
    # Create data directory if it doesn't exist
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        logger.info(f"Created data directory: {DATA_DIR}")
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=8000, debug=True) 