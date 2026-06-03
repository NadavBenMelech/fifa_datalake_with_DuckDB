import duckdb
import os
import shutil
from datetime import datetime

# ============================================================
# Configuration
# ============================================================

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DATA_PATH = os.path.join(PROJECT_DIR, "raw_data", "data")
FULL_LAKE_PATH = os.path.join(PROJECT_DIR, "full_datalake.ducklake")
TEMP_DIR = os.path.join(PROJECT_DIR, "duckdb_temp_storage")

# ============================================================
# Utility
# ============================================================

def log(message: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

# ============================================================
# Cleanup from previous runs
# ============================================================

for path in [FULL_LAKE_PATH, TEMP_DIR]:
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)

os.makedirs(TEMP_DIR, exist_ok=True)

if not os.path.exists(RAW_DATA_PATH):
    raise FileNotFoundError(f"Raw data path not found: {RAW_DATA_PATH}")

# ============================================================
# Initialize DuckDB
# ============================================================

log("Initializing DuckDB")
con = duckdb.connect()
con.execute(f"SET temp_directory='{TEMP_DIR}'")
con.execute("SET memory_limit='4GB'")

# ============================================================
# Step 1: Select FIFA World Cup matches
# ============================================================

log("Scanning matches (FIFA World Cup)")
matches_pattern = os.path.join(RAW_DATA_PATH, "matches", "*", "*.json")

con.sql(f"""
    CREATE OR REPLACE TABLE selected_matches AS
    SELECT
        match_id,
        match_date,
        competition.competition_name AS competition_name,
        season.season_name AS season_name,
        YEAR(CAST(match_date AS DATE)) AS year_part,
        MONTH(CAST(match_date AS DATE)) AS month_part
    FROM read_json_auto('{matches_pattern}', union_by_name=true)
    WHERE competition.competition_name = 'FIFA World Cup'
""")

match_count = con.sql("SELECT COUNT(*) FROM selected_matches").fetchone()[0]
log(f"Selected {match_count} matches")

if match_count == 0:
    raise RuntimeError("No FIFA World Cup matches found")

# ============================================================
# Step 2: Collect event files
# ============================================================

log("Collecting event files")

match_ids = [row[0] for row in con.sql("SELECT match_id FROM selected_matches").fetchall()]
event_files = []

for match_id in match_ids:
    path = os.path.join(RAW_DATA_PATH, "events", f"{match_id}.json")
    if os.path.exists(path):
        event_files.append(path)

log(f"Found {len(event_files)} event files")

# ============================================================
# Step 3: Build FULL Data Lake
# ============================================================

log("Creating FULL Data Lake")

con.sql(f"""
    CREATE OR REPLACE VIEW raw_events AS
    SELECT *
    FROM read_json_auto({event_files}, filename=true, union_by_name=true)
""")

con.sql(f"""
    COPY (
        SELECT
            e.*,
            m.competition_name,
            m.season_name,
            m.match_date,
            m.year_part,
            m.month_part
        FROM raw_events e
        JOIN selected_matches m
          ON CAST(
                regexp_extract(e.filename, '([0-9]+)\\.json$', 1)
             AS BIGINT) = m.match_id
    )
    TO '{FULL_LAKE_PATH}'
    (FORMAT PARQUET, PARTITION_BY (year_part, month_part))
""")

log(f"FULL Data Lake created at: {FULL_LAKE_PATH}")
