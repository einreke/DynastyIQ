Using NFLverse Data with a Custom API, n8n, and Supabase
Overview: We will download all available NFLverse data (play-by-play, player stats, rosters, etc.) and set up a local API (in a Docker container) to serve this data. Then we'll configure an n8n workflow to fetch data from the API and load it into your Supabase database. NFLverse (especially the nflfastR dataset) provides NFL play-by-play data back to 1999 with many advanced metrics
nflfastr.com
, and it is updated regularly (nightly during the season) with new games
nflfastr.com
. The NFLverse team recommends using their official data releases via tools like nflreadr (R) or nfl_data_py (Python) for easy, up-to-date access
github.com
. We'll use nfl_data_py (a Python library) to retrieve the data and build our solution.
Step 1: Set Up a Python Environment for NFLverse Data
Install Python and Dependencies: Ensure you have Python 3.6+ available. We'll use the nfl_data_py library (latest version 0.3.3 as of Sep 2024)
pypi.org
. This library is maintained by the NFLverse community and provides Python functions to pull all the NFLverse data (play-by-play, weekly/season stats, rosters, schedules, draft info, etc.)
pypi.org
. Install it (and other needed packages like pandas and a web framework) using pip. For example, create a requirements.txt with the following (or install via pip directly):
nfl_data_py==0.3.3
pandas>=1.0
Flask>=2.0    # or FastAPI, depending on your choice for the API
Then install with: pip install -r requirements.txt. This sets up nfl_data_py and our web framework for the API.
Verify Installation: After installation, you can verify by opening a Python shell and trying import nfl_data_py as nfl. Also check the version with nfl.__version__ (should correspond to the installed version). Now you're ready to use this library to download data.
Step 2: Download All NFLverse Data Locally
Next, we'll use nfl_data_py to retrieve the various NFL datasets and save them as flat files (CSV or JSON). The library functions will fetch data from the official NFLverse GitHub releases under the hood
github.com
, ensuring you get the complete and latest data. We will pull all available data. Key datasets include:
Play-by-Play data (detailed play-level data for every game, 1999 through current).
Weekly player stats (offensive/defensive stats aggregated by player-game).
Season-level stats (season-long player stats and advanced metrics).
Rosters (which players were on each team roster, by season and by week).
Schedules (game schedules and results by year).
Draft picks and values.
Combine results.
Team info (team names, logos, colors, etc.).
Depth charts (who is first/second string, etc., by year).
Injuries (weekly injury reports).
Next Gen Stats (NGS) data (advanced tracking stats like fastest ball-carriers, available from ~2016+).
ESPN/PFR advanced stats (additional metrics from external sources).
4th down decision data (if available via NFLverse, though this may be part of play-by-play or separate).
ID mappings (cross-references for player IDs across different data sources, useful for joins).
(And any other data in NFLverse; the nfl_data_py library covers most of these as import functions
pypi.org
pypi.org
.)
We'll write a Python script (e.g., download_data.py) to import each dataset and save to CSV. You can do this in segments to avoid using too much memory at once. For example, fetch play-by-play data year by year, or a range of years, then save incrementally. Below is a high-level outline of what the script might do:
import nfl_data_py as nfl
import pandas as pd

# 1. Play-by-Play data (all seasons 1999 through 2024):
all_years = list(range(1999, 2025))  # up to 2024 season; adjust as needed
for year in all_years:
    print(f"Downloading play-by-play for {year}...")
    pbp_df = nfl.import_pbp_data([year])  # fetch one season; returns a DataFrame
    pbp_df.to_csv(f"data/pbp_{year}.csv", index=False)
# The nfl.import_pbp_data function returns play-by-play for the specified years:contentReference[oaicite:8]{index=8}.
# We loop to save each year separately (you'll have files like pbp_1999.csv, pbp_2000.csv, ...).
Note: The play-by-play dataset is by far the largest (each season file might be ~20-30 MB, with ~50k plays and ~370 columns). By saving one season per file, it’s easier to manage and upload in chunks. All seasons combined cover regular and postseason games
nflfastr.com
, and the CSV columns include fields like game ID, teams, play description, down, distance, EPA, win probabilities, player IDs, etc. (See the nflfastR Field Descriptions for column details
nflfastr.com
).
# 2. Weekly player stats (e.g., offense/defense weekly summaries).
# The library may have something like:
weekly_df = nfl.import_weekly_data(all_years)
weekly_df.to_csv("data/weekly_stats.csv", index=False)
# This will fetch weekly stats for each player for all years available:contentReference[oaicite:11]{index=11}.
# If memory issues occur, do year by year similar to pbp.

# 3. Season-level stats (e.g., season averages or advanced metrics for players).
season_df = nfl.import_seasonal_data(all_years)
season_df.to_csv("data/season_stats.csv", index=False)

# 4. Rosters by season and by week:
rosters_season_df = nfl.import_seasonal_rosters(all_years)
rosters_season_df.to_csv("data/rosters_season.csv", index=False)
weekly_rosters_df = nfl.import_weekly_rosters(all_years)
weekly_rosters_df.to_csv("data/rosters_weekly.csv", index=False)

# 5. Team info, schedules, and outcomes:
team_info_df = nfl.import_team_desc()       # static info for all teams
team_info_df.to_csv("data/teams.csv", index=False)
schedules_df = nfl.import_schedules(all_years)
schedules_df.to_csv("data/schedules.csv", index=False)
win_totals_df = nfl.import_win_totals(all_years)   # Vegas win total over/unders
win_totals_df.to_csv("data/win_totals.csv", index=False)
scoring_lines_df = nfl.import_sc_lines(all_years)  # Vegas point spreads, etc.
scoring_lines_df.to_csv("data/scoring_lines.csv", index=False)
officials_df = nfl.import_officials(all_years)     # referees for games
officials_df.to_csv("data/officials.csv", index=False)

# 6. Draft data:
draft_picks_df = nfl.import_draft_picks(all_years)  # draft picks by year
draft_picks_df.to_csv("data/draft_picks.csv", index=False)
draft_values_df = nfl.import_draft_values()         # pick value charts (static)
draft_values_df.to_csv("data/draft_values.csv", index=False)

# 7. Combine results:
combine_years = list(range(2000, 2025))  # combine data available for these years
combine_df = nfl.import_combine_data(combine_years)
combine_df.to_csv("data/combine.csv", index=False)

# 8. Depth charts and injuries:
depth_df = nfl.import_depth_charts(all_years)
depth_df.to_csv("data/depth_charts.csv", index=False)
injuries_df = nfl.import_injuries(all_years)
injuries_df.to_csv("data/injuries.csv", index=False)

# 9. NextGen Stats (tracking data):
# Available stat types: "passing", "rushing", "receiving"
ngs_pass_df = nfl.import_ngs_data('passing', all_years)
ngs_pass_df.to_csv("data/ngs_passing.csv", index=False)
ngs_rush_df = nfl.import_ngs_data('rushing', all_years)
ngs_rush_df.to_csv("data/ngs_rushing.csv", index=False)
ngs_recv_df = nfl.import_ngs_data('receiving', all_years)
ngs_recv_df.to_csv("data/ngs_receiving.csv", index=False)

# 10. QBR data (ESPN QBR, can get NFL or college, seasonal or weekly):
qbr_weekly_df = nfl.import_qbr(all_years, level='nfl', frequency='weekly')
qbr_weekly_df.to_csv("data/qbr_weekly.csv", index=False)
qbr_season_df = nfl.import_qbr(all_years, level='nfl', frequency='season')
qbr_season_df.to_csv("data/qbr_season.csv", index=False)

# 11. Pro-Football-Reference (PFR) advanced stats:
pfr_pass_season_df = nfl.import_seasonal_pfr('pass', all_years)
pfr_pass_season_df.to_csv("data/pfr_passing.csv", index=False)
pfr_rush_season_df = nfl.import_seasonal_pfr('rush', all_years)
pfr_rush_season_df.to_csv("data/pfr_rushing.csv", index=False)
pfr_rec_season_df = nfl.import_seasonal_pfr('rec', all_years)
pfr_rec_season_df.to_csv("data/pfr_receiving.csv", index=False)
# (Similarly, you could fetch weekly PFR data if needed with import_weekly_pfr)

# 12. ID mappings for players:
ids_df = nfl.import_ids()  # maps players across NFL, fantasy platforms, etc.
ids_df.to_csv("data/player_ids.csv", index=False)
This script covers the major functions provided by nfl_data_py
pypi.org
pypi.org
. Running it will download all data and write out CSV files under a data/ directory. This may take some time (several minutes) because it's pulling a lot of data from GitHub releases. Make sure you have a good internet connection and sufficient disk space (the full data might be a few hundred MB in total, mainly due to the play-by-play files).
🔹 Tip: If you encounter memory issues loading very large datasets, you can break the downloads into smaller chunks (e.g. load one season at a time as we did for play-by-play). nfl_data_py will cache play-by-play data if you set cache=True
pypi.org
, which can help avoid re-downloading on subsequent runs. Since we saved CSVs, we effectively have our own cache on disk. You can also consider compressing CSVs (e.g. as CSV.gz) to save space; Pandas can read/write compressed files easily.
After running the download script, verify that all the CSV files are present and look correct. Open a few (like a play-by-play CSV) to ensure the data is there. Each CSV's columns should match what you expect (for example, pbp_2021.csv should have columns like play_id, game_id, home_team, away_team, down, yards_gained, ... etc., potentially hundreds of columns). The NFLverse Field Descriptions article is a helpful reference to understand these columns
nflfastr.com
.
Step 3: Create a Dockerized API to Serve the Data
Now that we have the data files, we will wrap them in a simple API service so that n8n can retrieve the data via HTTP. We'll use a lightweight Python web framework (Flask in this example) to create endpoints for each dataset. The API will run inside a Docker container.
Write the API Application (Flask app): Create a file app.py for the API. In this app, we'll define routes such that:
GET /pbp/<year> returns play-by-play data for the specified year (as JSON).
GET /rosters/season/<year> returns the season roster for that year.
GET /rosters/weekly/<year> returns weekly roster entries for that year.
GET /weekly_stats/<year>, /season_stats/<year> for player stats.
GET /schedules/<year>, /draft_picks/<year>, etc. for year-specific data.
GET /teams (no year needed, returns team info which is static).
GET /player_ids (static mapping data).
(You can adjust the endpoints and naming as desired; the key is to be able to retrieve each dataset on demand, usually filtered by year or type.)
We'll implement just a couple of these as examples:
from flask import Flask, jsonify
import pandas as pd

app = Flask(__name__)

# Example 1: Play-by-play data for a given year
@app.route('/pbp/<int:year>')
def get_pbp(year):
    try:
        df = pd.read_csv(f'data/pbp_{year}.csv')
    except FileNotFoundError:
        return jsonify({"error": f"No data for year {year}"}), 404
    # Convert DataFrame to list of dicts (records) for JSON response
    data = df.to_dict(orient='records')
    return jsonify(data)

# Example 2: Season roster for a given year
@app.route('/rosters/season/<int:year>')
def get_season_roster(year):
    df = pd.read_csv('data/rosters_season.csv')
    year_df = df[df['season'] == year]   # filter by season column (assuming it's named 'season')
    data = year_df.to_dict(orient='records')
    return jsonify(data)

# Example 3: Team info (no year, static data)
@app.route('/teams')
def get_teams():
    df = pd.read_csv('data/teams.csv')
    return jsonify(df.to_dict(orient='records'))

# (You would add similar routes for other endpoints: weekly_stats/<year>, draft_picks/<year>, etc.,
# using the corresponding CSV files. Filtering by year assumes there's a 'season' or 'year' column.)
In the above:
We read the CSV on each request and return JSON. This is simplest for correctness, but not the most efficient. Optimization: If your container has enough memory, you might pre-load some frequently used data at startup (or cache it after the first request) to avoid reading from disk repeatedly. For initial simplicity, reading per request is fine.
Large responses: When requesting play-by-play for a full year, the JSON response could be tens of MB (e.g., ~50k plays). Ensure your system can handle this. If needed, you can paginate the data (e.g., add query params for ?start= and ?limit= to return subsets) or request one week at a time. For now, year-by-year JSON is an acceptable chunk size for n8n to handle in batches.
Endpoints like /rosters/season/<year> read a combined file and filter by year. We could also split rosters by year into separate files to mirror the pbp approach. Either approach works; filtering a combined file might use more memory, but rosters data is much smaller than play-by-play.
Test the Flask app locally: Run python app.py (which will start the Flask development server on default port 5000) or use flask run. Then open a browser or use curl to test a couple of endpoints, e.g. http://localhost:5000/pbp/2021 (this should return a large JSON of 2021 plays), or http://localhost:5000/teams to see team info. This helps verify that your code and data files are correct before containerizing. (Press Ctrl+C to stop the test server.)
Dockerize the API Service: Create a Dockerfile to containerize this application. For example:
FROM python:3.10-slim
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application code and data
COPY app.py . 
COPY data/ ./data/

# Expose port (if needed, for documentation)
EXPOSE 8000

# Start the Flask server on container launch
# Using Flask's built-in server for simplicity (good for dev/testing)
CMD ["python", "app.py", "--host=0.0.0.0", "--port=8000"]
In this Dockerfile:
We use a lightweight Python base image and install our requirements (Flask, pandas, nfl_data_py – though nfl_data_py might not be needed at runtime if data is already downloaded).
We copy the app.py and the data directory with all CSV files into the image. This means the image will contain all the data. Note: This can make the image quite large (hundreds of MB). Alternatively, you could mount the data directory at runtime instead of baking it into the image.
We set the container to run our Flask app on port 8000. Flask's development server is fine for small-scale use. For a more robust production setup, you might use Gunicorn or Uvicorn (especially if using FastAPI) – not strictly necessary for this internal pipeline.
Now build the image. In the directory with the Dockerfile, run:
docker build -t nflverse-api .
This will create a Docker image named "nflverse-api". Once built, run a container from it:
docker run -d -p 8000:8000 --name nflverse_api nflverse-api
This starts the container in detached mode, mapping port 8000 of the container to port 8000 on your host machine. The Flask app should now be running inside Docker.
Test the API in Docker: Just as before, try accessing http://localhost:8000/teams or other endpoints, but now it’s served by the Docker container. If you're running Docker on a VM or remote server, adjust the host URL accordingly. Ensure you get valid responses (JSON data) from the container.
🔹 Networking Tip: If your n8n instance runs in Docker as well, it needs network access to the API container. The simplest way, if both are on the same host, is to attach them to the same Docker network. For example, if you use docker-compose you can define both the n8n service and this api service on a common network and refer to the API by its container name. If running separately, you can use --network=host (on Linux) for simplicity or publish the API port as we did and use the host's address. On Docker Desktop (Mac/Windows), you might use host.docker.internal as the hostname from n8n to reach the host machine. In summary, ensure that n8n can reach the API's IP/port. For instance, if both are on the default bridge network, you could docker network create n8n-net and run both containers with --network n8n-net, then use http://nflverse_api:8000 (the container name) as the endpoint URL in n8n.*
Step 4: Set Up Supabase Tables to Match the Data
Before importing data into Supabase, you need to create tables with the appropriate schema (columns) to receive the data. You mentioned you created a new table in Supabase – likely you'll actually need multiple tables, since NFLverse data spans many different shapes (you wouldn't put roster data and play-by-play data in one table, for example). Plan your tables: For clarity, decide on a table structure for each dataset. For example, you might create tables such as:
nfl_pbp – for play-by-play (all years combined; include a season or year column).
nfl_weekly_stats – for weekly player stats.
nfl_season_stats – for season player stats.
nfl_rosters – for roster data (could separate season_rosters vs weekly_rosters, or combine with a column indicating if it's weekly).
nfl_schedule – for schedule/results.
nfl_draft_picks, nfl_combine, nfl_depth_charts, nfl_injuries, nfl_ngs_passing, etc., as needed.
nfl_teams – for team info (one-time static data).
nfl_player_ids – for the ID mapping table.
Each table's columns should correspond to the fields in the CSV/JSON data. The field names from NFLverse are usually lowercase with underscores, which is great for Postgres. You can find detailed field lists in the NFLverse documentation (for example, the Field Descriptions article for play-by-play data
nflfastr.com
). Here are some tips:
Using Supabase UI (Table Editor): Supabase provides a way to create a table by importing a CSV. If you have a CSV file ready, you can go to your Supabase project's Table Editor, choose "New Table", and there is an option to "Import data from CSV"
supabase.com
. This can auto-create columns of appropriate type based on the CSV content. You might do this for one of the datasets to save time. For instance, you could upload pbp_2021.csv when creating a new nfl_pbp table; Supabase will infer the column names and types from that file. Review the types it chooses – sometimes string columns or columns with mixed data get set as text. You may want to adjust types (e.g., ensure numeric fields are integer or numeric, boolean fields are booleans, etc.).
If the import option is not directly visible for an existing table, note that you can only import CSV when creating a new table (as of current Supabase UI)
medium.com
. So plan to create each table by importing one CSV sample. Another approach: create the table structure first (manually or via SQL), then use the "Import CSV" to add rows.
Manual schema creation: Alternatively, you can define tables via SQL. For example, using the Supabase SQL editor or psql, you might write CREATE TABLE nfl_pbp (...) with all the columns. Writing out 300+ columns for play-by-play is tedious, so generating this via a script might help. One trick: you could use the pandas DataFrame dtypes to suggest SQL types. For instance:
import pandas as pd
df = pd.read_csv("data/pbp_2021.csv", nrows=100)  # read a sample
for col, dtype in df.dtypes.items():
    col = col.lower()
    if dtype.name.startswith('int') or dtype.name.startswith('uint'):
        sql_type = 'INTEGER'
    elif dtype.name.startswith('float'):
        sql_type = 'DOUBLE PRECISION'
    else:
        sql_type = 'TEXT'
    print(f'"{col}" {sql_type},')
This will print a list of column definitions you can copy into a CREATE TABLE statement. You’d still need to tweak some (e.g., IDs might be better as TEXT if they have leading zeros or special format, and very large ints might require BIGINT, etc.). But it accelerates the process.
Supabase table considerations: Supabase (PostgreSQL) has some reserved words and case sensitivity rules. Since NFLverse columns are lowercase and often not reserved words, you should be fine. If any column name is problematic, you can double-quote it or rename it. Also, decide on primary keys or indexes. For example, the play-by-play table might use a composite primary key of (game_id, play_id) or just a surrogate id. It's not required to set keys for the data load, but could be useful later for queries.
Create all the necessary tables in your Supabase database with the above in mind. Double-check that the column names exactly match what your data will have, so that inserts from n8n won't fail due to mismatched names.
Step 5: Configure n8n Workflow to Load Data into Supabase
With the API running and the Supabase tables ready, the final piece is an n8n workflow that pulls from the API and pushes to the database. You can design this as one workflow that iterates over each dataset (and year) or multiple workflows for different datasets. Here we'll outline one approach for the play-by-play data, since it's the largest and a bit of a centerpiece.
Set up n8n credentials: In n8n, add a new HTTP Request node (for calling our API) and a Supabase node (to insert into the DB). Also configure your Supabase credentials in n8n (under Credentials, add Supabase with your URL and service role API key or anon key if write is allowed). Test the Supabase connection if possible.
HTTP Request Node (GET data):
Set the HTTP node to GET http://<API_HOST>:8000/pbp/2021 (for example). Replace <API_HOST> with the appropriate address. If n8n is running on the same host as the API, you might use localhost (if n8n is not containerized or using host network). If both are in Docker on the same custom network, use the container name (e.g., http://nflverse_api:8000/pbp/2021). Ensure this URL is reachable from within n8n.
You will eventually loop this through all years, but first test with one year. Execute the HTTP node for, say, 2021. It should output an array of objects (each object is one play). The HTTP node in n8n will, by default, return the response data in a single item (with the array inside). However, you can change the Response Format to "JSON" and enable an option "Split Into Items" if available (so that n8n treats each element of the JSON array as a separate item). If such an option isn't present, you'll get one item containing the entire array.
If you get one big array, you can use an n8n Function node after to split it. For example, a Function node with code:
// Assume items[0].json contains the array from API
const plays = items[0].json;
return plays.map(play => ({ json: play }));
This will output one n8n item per play (with the play object as json).
The goal is to have n8n items such that each item corresponds to one row to insert into Supabase.
Supabase Node (Insert rows):
Add a Supabase node connected to the output of the HTTP (or Function) node. Configure it to Create a new row in the appropriate table (e.g., nfl_pbp). Map each column from the incoming item to the correct field in the table. With n8n's UI, you can select the fields via expressions. For example, for a column game_id in Supabase, set the value to an expression like {{$json["game_id"]}} which takes the value from the incoming JSON (one play). Do this mapping for all relevant fields. n8n might offer to select all if the names match exactly.
Because the play-by-play has so many fields, doing this mapping manually is tedious. A shortcut: if using the Supabase node's Parameters section, there's usually an "Add Field" button for each column. If names are identical, you can try switching the node to "Map Input" mode where you provide a JavaScript object. Alternatively, consider using an HTTP Request node to call Supabase's REST API directly for bulk insert (this way you can send the whole JSON array in one request). For simplicity, let's assume we'll use the Supabase node in a straightforward way.
When executed, the Supabase node will run once per input item by default (creating rows one by one). This means if we pass 50,000 plays, it will make 50k insert calls. That is quite slow and not recommended to do all at once. You might want to limit batches or use Supabase's ability to insert multiple rows in a single API call. If using the built-in Supabase node, check if it supports an array of items (some nodes allow batching). If not, you could use a batch size (for example, handle one season at a time).
Looping over years: To get all years of play-by-play, you can create a loop in n8n:
Use a Function (or Set) node at the start to generate a list of years, e.g. output items like { "year": 1999 }, { "year": 2000 }, ..., { "year": 2024 }.
Then feed that into the HTTP node by using an expression in the URL: http://nflverse_api:8000/pbp/{{$json["year"]}}. This way, the HTTP Request node will execute once for each year item (n8n will handle this automatically – it iterates over input items).
Following that, you might have another loop or simply let the Supabase node handle each play insertion. A possibly better approach is to have the Supabase insertion also inside the loop per year, to avoid memory explosion in n8n. For example, you could do:
Function (generate years) -> Split In Batches node (an n8n node that can iterate batch-by-batch) to take one year at a time -> HTTP Request for that year -> split into play items -> Supabase node inserts plays -> then loop back to get next batch (year). This sequentially processes one season at a time, which is more manageable.
Configure the Split In Batches with batch size 1 (one year per iteration). After the Supabase node, connect it back to the Split node's "next" output to continue the loop.
Test with a small sample: It's wise to test this process on a smaller scale before doing all data:
Try just one year (as we did with 2021) and insert into a temporary table or limit to a few rows (you could modify the API to support a query param like ?limit=100 for testing).
Ensure that rows appear in Supabase with correct values and types.
Monitor the Supabase logs or table for any errors (type mismatches, etc.). If you see errors, you may need to adjust the table schema or transform the data in n8n. For example, null values might need special handling, or very large integers might exceed int4 range (switch those columns to bigint).
Run the full import: Once confident, execute the n8n workflow to process all years and all datasets. This could take a while. The play-by-play years (1999-2024) are the heaviest part; other datasets like rosters or schedules are much smaller. Keep an eye on memory and time:
n8n might consume a lot of memory when holding tens of thousands of items. If this is an issue, the batch approach (one year at a time) is crucial.
Supabase might rate-limit or refuse too many rapid requests. If inserting one row at a time in a loop, consider adding a small delay or using the Supabase REST API with bulk insert (to send, say, 1000 rows per request). The Supabase HTTP API (PostgREST) allows posting an array of JSON objects to insert multiple rows in one call, which is much more efficient. For example, you could replace the Supabase node with an HTTP node that POSTs to https://<your_supabase_id>.supabase.co/rest/v1/nfl_pbp with the JSON array and appropriate apikey and Authorization header. This is an advanced optimization if needed.
If anything fails partway (network glitch, etc.), you might need to restart for the remaining data. You could keep track of which years completed to resume accordingly.
After running, verify in Supabase that the tables are populated. For instance, SELECT COUNT(*) FROM nfl_pbp; should show the number of plays (~1 million+ across all years). You can also spot-check a few rows (join with the teams table to verify team names, etc.).
(Optional) Step 6: Automate Updates for New Data
We initially skipped automating updates, but to note: NFLverse data is updated as new games are played (weekly during the season). To keep your Supabase in sync, you can schedule the n8n workflow to run periodically (e.g., every day or every Tuesday after Monday Night Football to catch updates). The update process would likely fetch only recent data:
You might modify the API to have an endpoint like /pbp/recent or use the year and week to get last week's plays. However, since the data sources are updated nightly, you could simply re-fetch the latest season's data regularly.
In n8n, use a Cron node to trigger weekly. Then have logic to fetch only the current season (to avoid reloading all historical data each time).
Alternatively, incorporate an "upsert" logic instead of plain insert (Supabase node has an Upsert option or use the PostgREST UPSERT by sending a on_conflict query param). This way, if a row (play) already exists, it gets updated. You would need a unique key in the table (e.g., primary key on game_id, play_id for pbp) for upsert to work.
For now, with the initial load complete, you have a working pipeline: NFLverse data -> Docker API -> n8n -> Supabase. You can query the data from Supabase for your projects or connect it to visualization tools. Good luck!

Summary Table Example
Dataset	Table Name	Use Case Example
Play-by-play	nfl_pbp	Deep analytics, win prob, EPA
Weekly player stats	nfl_weekly_stats	Fantasy, weekly trends
Season stats	nfl_season_stats	Awards, leaderboards
Rosters	nfl_rosters	Player-team mapping
Schedules	nfl_schedules	Game context, results
Draft picks/values	nfl_draft_picks	Draft analysis
Combine results	nfl_combine	Scouting, athleticism
Team info	nfl_teams	Joins, display
Depth charts	nfl_depth_charts	Player roles, injuries
Injuries	nfl_injuries	Availability, context
Next Gen Stats	nfl_ngs_passing etc.	Advanced tracking
PFR/ESPN advanced	nfl_pfr_passing etc.	Efficiency, advanced analytics
4th down data	nfl_4th_down	Decision analysis
ID mappings	nfl_player_ids	Joins across datasets


Sources
NFLverse nflfastR documentation (data availability and updates)
nflfastr.com
nflfastr.com
NFLverse nflreadr and data repository info (recommending official releases and tools)
github.com
nfl_data_py library description and capabilities (Python access to NFLverse data)
pypi.org
nfl_data_py usage examples (functions for various data imports)
pypi.org
pypi.org
Supabase documentation on importing CSV to create tables
supabase.com
medium.com
 (for schema setup guidance)
nflfastR Field Descriptions (for understanding schema, via nflfastr site)
nflfastr.com
Citations
Favicon
An R package to quickly obtain clean and tidy NFL play by play data • nflfastR

https://www.nflfastr.com
Favicon
An R package to quickly obtain clean and tidy NFL play by play data • nflfastR

https://www.nflfastr.com
Favicon
GitHub - nflverse/nflverse-pbp: builds play by play and player stats for nflverse/nflverse-data

https://github.com/nflverse/nflverse-pbp
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
An R package to quickly obtain clean and tidy NFL play by play data • nflfastR

https://www.nflfastr.com
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
nfl-data-py·PyPI

https://pypi.org/project/nfl-data-py/
Favicon
Import data into Supabase

https://supabase.com/docs/guides/database/import-data
Favicon
How to import CSV into Supabase - Medium

https://medium.com/@isaacyong/how-to-import-csv-into-supabase-20d71e3dfa55