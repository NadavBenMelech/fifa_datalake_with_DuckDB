# ============================================================
# this script creates a SAMPLE Data Lake.
# run only aftter running 'part_B_create_full_datalake.py'
# ============================================================

import duckdb
import os
import shutil
from datetime import datetime

# ============================================================
# Configuration
# ============================================================

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

FULL_LAKE_PATH = os.path.join(PROJECT_DIR, "full_datalake.ducklake")
SAMPLE_LAKE_PATH = os.path.join(PROJECT_DIR, "sample_datalake.ducklake")
PARQUET_GLOB = f"{SAMPLE_LAKE_PATH}/**/*.parquet"

# sample configuration
SAMPLE_YEARS = [1958, 1970, 2018]
ROWS_PER_YEAR = 15000  # for row limit per year

# ============================================================
# Utility
# ============================================================

def log(message: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

# ============================================================
# Cleanup from previous runs
# ============================================================

if os.path.exists(SAMPLE_LAKE_PATH):
    shutil.rmtree(SAMPLE_LAKE_PATH, ignore_errors=True)

if not os.path.exists(FULL_LAKE_PATH):
    raise FileNotFoundError(
        "Full Data Lake not found. Run part_B_create_full_datalake.py first."
    )

# ============================================================
# Initialize DuckDB
# ============================================================

log("Initializing DuckDB")
con = duckdb.connect()

# ============================================================
# Build SAMPLE Data Lake
# ============================================================

log("Creating SAMPLE Data Lake")

con.sql(f"""
    COPY (
        SELECT *
        FROM (
            SELECT *,
                   ROW_NUMBER() OVER (
                       PARTITION BY year_part
                       ORDER BY RANDOM()
                   ) AS rn
            FROM read_parquet('{FULL_LAKE_PATH}/**/*.parquet')
            WHERE year_part IN ({",".join(map(str, SAMPLE_YEARS))})
        )
        WHERE rn <= {ROWS_PER_YEAR} --option to limit rows
    )
    TO '{SAMPLE_LAKE_PATH}'
    (FORMAT PARQUET, PARTITION_BY (year_part, month_part))
""")

log(f"SAMPLE Data Lake created at: {SAMPLE_LAKE_PATH}")

# ============================================================
# Sample distribution validation
# ============================================================

log("Sample distribution: events per year")
con.sql(f"""
    SELECT year_part, COUNT(*) AS events_count
    FROM read_parquet('{PARQUET_GLOB}')
    GROUP BY year_part
    ORDER BY year_part
""").show()

log("Sample distribution: event types")
con.sql(f"""
    SELECT type.name AS event_type, COUNT(*) AS cnt
    FROM read_parquet('{PARQUET_GLOB}')
    GROUP BY type.name
    ORDER BY cnt DESC
""").show()

log("Sample distribution: number of distinct matches")
con.sql(f"""
    SELECT COUNT(DISTINCT match_date) AS distinct_matches
    FROM read_parquet('{PARQUET_GLOB}')
""").show()

log("Sample Data Lake creation and validation completed")
