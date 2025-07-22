# NFLverse API

A custom API service that provides access to NFLverse data (NFL play-by-play, player stats, rosters, etc.) with integration support for n8n and Supabase.

## Features

- **Complete NFLverse Data**: Play-by-play data from 1999 to present, player stats, rosters, schedules, draft data, and more
- **RESTful API**: Clean HTTP endpoints for easy integration
- **Docker Support**: Containerized for easy deployment
- **Pagination**: Built-in pagination for large datasets
- **Health Monitoring**: Health check endpoints for monitoring
- **n8n Integration**: Ready for n8n workflow automation
- **Supabase Ready**: Structured for easy data import to Supabase

## Quick Start

### Prerequisites

- Python 3.8+ (for local development)
- Docker and Docker Compose (for containerized deployment)
- Internet connection for data download

### Option 1: Docker Deployment (Recommended)

1. **Clone and navigate to the project**:
   ```bash
   cd nflverse-api
   ```

2. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

3. **Download the data** (first time only):
   ```bash
   # In a new terminal, run the data download script
   docker-compose exec nflverse-api python download_data.py
   ```

4. **Access the API**:
   - API Base URL: `http://localhost:8000`
   - Health Check: `http://localhost:8000/health`
   - API Documentation: `http://localhost:8000/`

### Option 2: Local Development

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Download the data**:
   ```bash
   python download_data.py
   ```

3. **Run the API**:
   ```bash
   python app.py
   ```

## API Endpoints

### Core Data Endpoints

| Endpoint | Description | Parameters |
|----------|-------------|------------|
| `GET /` | API information and available endpoints | None |
| `GET /health` | Health check endpoint | None |
| `GET /pbp/{year}` | Play-by-play data for specific year | `page`, `per_page` |
| `GET /rosters/season/{year}` | Season roster data | None |
| `GET /rosters/weekly/{year}` | Weekly roster data | None |
| `GET /weekly_stats/{year}` | Weekly player statistics | None |
| `GET /season_stats/{year}` | Season player statistics | None |
| `GET /schedules/{year}` | Game schedules and results | None |

### Additional Data Endpoints

| Endpoint | Description | Parameters |
|----------|-------------|------------|
| `GET /teams` | Team information (static) | None |
| `GET /draft_picks/{year}` | Draft picks by year | None |
| `GET /combine/{year}` | NFL Combine results | None |
| `GET /depth_charts/{year}` | Team depth charts | None |
| `GET /injuries/{year}` | Injury reports | None |
| `GET /player_ids` | Player ID mappings | None |

### Query Parameters

- `page`: Page number for pagination (default: 1)
- `per_page`: Number of records per page (default: 1000, max: 10000)

### Example API Calls

```bash
# Get play-by-play data for 2023 (first 1000 plays)
curl "http://localhost:8000/pbp/2023"

# Get play-by-play data for 2023 (page 2, 500 plays per page)
curl "http://localhost:8000/pbp/2023?page=2&per_page=500"

# Get team information
curl "http://localhost:8000/teams"

# Get 2023 season roster
curl "http://localhost:8000/rosters/season/2023"

# Health check
curl "http://localhost:8000/health"
```

## Data Download

The `download_data.py` script downloads all available NFLverse data:

- **Play-by-play data**: 1999-present (separate files per year)
- **Player stats**: Weekly and seasonal statistics
- **Rosters**: Season and weekly roster data
- **Schedules**: Game schedules and results
- **Team data**: Team information and metadata
- **Draft data**: Draft picks and values
- **Combine data**: NFL Combine results
- **Depth charts**: Team depth chart information
- **Injury data**: Injury reports
- **Player IDs**: Cross-reference mappings
- **NextGen Stats**: Advanced tracking data (2016+)

### Download Options

```bash
# Download all data (takes 10-30 minutes)
python download_data.py

# Download specific datasets (modify download_data.py)
# The script downloads data year by year to manage memory usage
```

## n8n Integration

### Setting up n8n workflow

1. **Add HTTP Request node**:
   - Method: GET
   - URL: `http://localhost:8000/pbp/2023` (or your API host)
   - Response Format: JSON

2. **Add Supabase node**:
   - Operation: Insert
   - Table: `nfl_pbp` (or your table name)
   - Map fields from HTTP response to table columns

3. **Add Loop node** (for multiple years):
   - Generate years: 1999-2024
   - Use expression: `http://localhost:8000/pbp/{{$json.year}}`

### Example n8n Workflow

```javascript
// Function node to generate years
const years = [];
for (let year = 1999; year <= 2024; year++) {
  years.push({ year: year });
}
return years;

// HTTP Request node
// URL: http://localhost:8000/pbp/{{$json.year}}

// Supabase node
// Table: nfl_pbp
// Map: game_id, play_id, season, etc.
```

## Supabase Integration

### Creating Tables

1. **Use Supabase Table Editor**:
   - Create new table
   - Import CSV option (upload a sample file)
   - Review and adjust column types

2. **Manual SQL creation**:
   ```sql
   -- Example for play-by-play table
   CREATE TABLE nfl_pbp (
     play_id TEXT PRIMARY KEY,
     game_id TEXT,
     season INTEGER,
     week INTEGER,
     -- ... other columns
   );
   ```

### Recommended Table Structure

- `nfl_pbp`: Play-by-play data (all years)
- `nfl_weekly_stats`: Weekly player statistics
- `nfl_season_stats`: Season player statistics
- `nfl_rosters`: Roster data (season + weekly)
- `nfl_schedules`: Game schedules
- `nfl_teams`: Team information
- `nfl_draft_picks`: Draft data
- `nfl_combine`: Combine results
- `nfl_depth_charts`: Depth charts
- `nfl_injuries`: Injury reports
- `nfl_player_ids`: Player ID mappings

## Troubleshooting

### Common Issues

1. **Pandas installation fails on Windows**:
   ```bash
   # Use pre-compiled wheels
   pip install --only-binary=all pandas
   
   # Or install Visual Studio Build Tools
   # Download from: https://visualstudio.microsoft.com/downloads/
   ```

2. **Memory issues during data download**:
   - The script downloads year by year to manage memory
   - Close other applications during download
   - Consider downloading specific years only

3. **Docker build fails**:
   ```bash
   # Clean Docker cache
   docker system prune -a
   
   # Rebuild without cache
   docker-compose build --no-cache
   ```

4. **API not responding**:
   ```bash
   # Check container status
   docker-compose ps
   
   # Check logs
   docker-compose logs nflverse-api
   
   # Test health endpoint
   curl http://localhost:8000/health
   ```

### Performance Tips

- **Large datasets**: Use pagination for play-by-play data
- **Memory usage**: The API reads CSV files on-demand
- **Caching**: Consider adding Redis for frequently accessed data
- **Database**: Use Supabase's bulk insert for better performance

## Data Updates

NFLverse data is updated regularly during the season. To keep your data current:

1. **Manual updates**:
   ```bash
   # Re-run download script
   python download_data.py
   ```

2. **Automated updates** (with n8n):
   - Schedule workflow to run weekly
   - Use upsert operations in Supabase
   - Only download recent data

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Resources

- [NFLverse Documentation](https://www.nflfastr.com/)
- [nfl_data_py Library](https://pypi.org/project/nfl-data-py/)
- [n8n Documentation](https://docs.n8n.io/)
- [Supabase Documentation](https://supabase.com/docs) 