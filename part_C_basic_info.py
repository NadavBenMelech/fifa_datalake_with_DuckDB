# ============================================================
# Part C – Basic Information and Metadata Exploration
# ============================================================

import duckdb
import os
from datetime import datetime

# ============================================================
# Configuration
# ============================================================

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

FULL_LAKE = os.path.join(PROJECT_DIR, "full_datalake.ducklake")
SAMPLE_LAKE = os.path.join(PROJECT_DIR, "sample_datalake.ducklake")

# =========here requires a change of examiner!!!================
# set to True to run on the sample data lake
USE_SAMPLE = False

DATA_LAKE_PATH = SAMPLE_LAKE if USE_SAMPLE else FULL_LAKE
PARQUET_GLOB = os.path.join(DATA_LAKE_PATH, "**", "*.parquet")

# ============================================================
# Utility
# ============================================================

def log(message: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

def print_one_line(label: str, value):
    print(f"{label}: {value}")

if not os.path.exists(DATA_LAKE_PATH):
    raise FileNotFoundError(f"Data Lake not found at: {DATA_LAKE_PATH}")

# ============================================================
# Initialize DuckDB
# ============================================================

log("Connecting to Data Lake")
con = duckdb.connect()

# ============================================================
# 1) Total rows (single line, not a table)
# ============================================================

log("Total number of rows")
total_rows = con.sql(f"""
    SELECT COUNT(*) AS total_rows
    FROM read_parquet('{PARQUET_GLOB}')
""").fetchone()[0]
print_one_line("total_rows", total_rows)

# ============================================================
# 2) Schema (table is fine here)
# ============================================================

log("Schema (columns and types)")
schema_df = con.sql(f"""
    DESCRIBE
    SELECT *
    FROM read_parquet('{PARQUET_GLOB}')
""").df()
print_one_line("num_columns", len(schema_df))
con.sql(f"""
    DESCRIBE
    SELECT *
    FROM read_parquet('{PARQUET_GLOB}')
""").show()

# ============================================================
# 3) 10 sample rows (table is required)
# ============================================================

log("Sample rows (10)")
con.sql(f"""
    SELECT *
    FROM read_parquet('{PARQUET_GLOB}')
    LIMIT 10
""").show()

# ============================================================
# 4) NULL count per column (print each as one line)
# ============================================================

log("NULL count per column")

columns = schema_df["column_name"].tolist()

for col in columns:
    nulls = con.sql(f"""
        SELECT COUNT(*) - COUNT("{col}") AS null_count
        FROM read_parquet('{PARQUET_GLOB}')
    """).fetchone()[0]
    print_one_line(f"nulls[{col}]", nulls)

# ============================================================
# 5) Metadata – Parquet files list + count
#    IMPORTANT: avoid filename collision by naming it 'src_file'
# ============================================================

log("Number of Parquet files in the Data Lake")
parquet_files_count = con.sql(f"""
    SELECT COUNT(DISTINCT src_file) AS parquet_files_count
    FROM read_parquet('{PARQUET_GLOB}', filename=true, filename='src_file')
""").fetchone()[0]
print_one_line("parquet_files_count", parquet_files_count)

log("List of Parquet files (relative paths)")
con.sql(f"""
    SELECT DISTINCT src_file AS relative_path
    FROM read_parquet('{PARQUET_GLOB}', filename=true, filename='src_file')
    ORDER BY relative_path
""").show()

# ============================================================
# 6) Small content overview (compact)
# ============================================================

log("Events per year (distribution check)")
con.sql(f"""
    SELECT year_part, COUNT(*) AS events_count
    FROM read_parquet('{PARQUET_GLOB}')
    GROUP BY year_part
    ORDER BY year_part
""").show()

log("Most common event types (top 10)")
con.sql(f"""
    SELECT type.name AS event_type, COUNT(*) AS cnt
    FROM read_parquet('{PARQUET_GLOB}')
    GROUP BY type.name
    ORDER BY cnt DESC
    LIMIT 10
""").show()

log("Done – Part C completed successfully")
