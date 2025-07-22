# NFLverse API - Quick Start Guide

## ✅ Current Status
Your API is now running successfully at `http://localhost:8000`

## 🚀 Next Steps

### 1. Download NFLverse Data
Open a new terminal and run:
```bash
python download_data.py
```

This will download all available NFLverse data (takes 10-30 minutes):
- Play-by-play data (1999-2024)
- Player statistics (weekly and seasonal)
- Team rosters and schedules
- Draft data and combine results
- And much more!

### 2. Test the API with Data
Once data is downloaded, test these endpoints:

```bash
# Get team information
curl http://localhost:8000/teams

# Get 2023 play-by-play data (first 1000 plays)
curl http://localhost:8000/pbp/2023

# Get 2023 season roster
curl http://localhost:8000/rosters/season/2023

# Get 2023 schedule
curl http://localhost:8000/schedules/2023
```

### 3. n8n Integration
In n8n, create a new workflow:

1. **HTTP Request Node**:
   - Method: GET
   - URL: `http://localhost:8000/pbp/2023`
   - Response Format: JSON

2. **Supabase Node**:
   - Operation: Insert
   - Table: `nfl_pbp`
   - Map fields from response to table columns

### 4. Docker Alternative
If you prefer Docker:
```bash
# Stop the current API (Ctrl+C)
# Then run:
docker-compose up --build

# Download data in Docker:
docker-compose exec nflverse-api python download_data.py
```

## 📊 Available Data Types

| Data Type | Endpoint | Years Available |
|-----------|----------|-----------------|
| Play-by-Play | `/pbp/{year}` | 1999-2024 |
| Weekly Stats | `/weekly_stats/{year}` | 1999-2024 |
| Season Stats | `/season_stats/{year}` | 1999-2024 |
| Season Rosters | `/rosters/season/{year}` | 1999-2024 |
| Weekly Rosters | `/rosters/weekly/{year}` | 1999-2024 |
| Schedules | `/schedules/{year}` | 1999-2024 |
| Teams | `/teams` | Static |
| Draft Picks | `/draft_picks/{year}` | 1999-2024 |
| Combine | `/combine/{year}` | 2000-2024 |
| Depth Charts | `/depth_charts/{year}` | 1999-2024 |
| Injuries | `/injuries/{year}` | 1999-2024 |
| Player IDs | `/player_ids` | Static |

## 🔧 Troubleshooting

### API Not Responding
```bash
# Check if API is running
curl http://localhost:8000/health

# Restart API
python app.py
```

### Data Download Issues
```bash
# Check internet connection
# Try downloading specific years by modifying download_data.py
# Check available disk space
```

### n8n Connection Issues
- Ensure n8n can reach `localhost:8000`
- If using Docker, use container name: `http://nflverse-api:8000`
- Check firewall settings

## 📈 Performance Tips

- **Large datasets**: Use pagination (`?page=1&per_page=1000`)
- **Memory usage**: API reads CSV files on-demand
- **Database**: Use Supabase bulk insert for better performance
- **Updates**: Re-run download script weekly during season

## 🎯 Example Use Cases

1. **Fantasy Football Analysis**: Use player stats and play-by-play data
2. **Betting Models**: Analyze historical game data and trends
3. **Player Scouting**: Combine combine data with performance stats
4. **Team Analysis**: Study roster changes and depth charts
5. **Injury Tracking**: Monitor injury reports and player availability

## 📞 Support

- Check the full `README.md` for detailed documentation
- Review `app.py` for API endpoint implementations
- See `download_data.py` for data download logic
- Use `setup.py` for automated setup assistance

Your NFLverse API is ready to use! 🏈 