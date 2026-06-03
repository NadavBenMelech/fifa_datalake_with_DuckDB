import duckdb
import sqlite3
import os
import pandas as pd
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FULL_LAKE_PATH = os.path.join(PROJECT_DIR, "full_datalake.ducklake")
GOLD_DB_PATH = os.path.join(PROJECT_DIR, "fifa_worldcup_gold.db")
PARQUET_PATTERN = os.path.join(FULL_LAKE_PATH, "**", "*.parquet")

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

log("Starting ETL process (Smart Shot Selection)...")

if os.path.exists(GOLD_DB_PATH):
    try:
        os.remove(GOLD_DB_PATH)
    except:
        pass

con = duckdb.connect()
sqlite_con = sqlite3.connect(GOLD_DB_PATH)

# ============================================================
# 1. Underdog Wins
# Analysis: identifies matches where teams scored significantly
# more goals than expected based on total xG (luck-driven wins).
# ============================================================
log("Processing Q1: Underdog Wins...")
con.sql(f"""
    SELECT 
        team.name as team_name,
        match_date,
        COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) as goals,
        ROUND(SUM(shot.statsbomb_xg), 2) as total_xg,
        ROUND(COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) - SUM(shot.statsbomb_xg), 2) as luck_factor
    FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
    WHERE type.name = 'Shot'
    GROUP BY team.name, match_date
    HAVING goals > total_xg
    ORDER BY luck_factor DESC
    LIMIT 10
""").df().to_sql("underdog_wins", sqlite_con, index=False)

# ============================================================
# 2. Shot Strategy
# Analysis: compares shot volume, average shot distance, and
# average xG per shot to reveal team shot selection patterns.
# ============================================================
log("Processing Q2: Shot Strategy...")
con.sql(f"""
    SELECT 
        team.name as team_name,
        COUNT(*) as total_shots,
        -- איכות הבעיטה הממוצעת (xG לבעיטה)
        ROUND(AVG(shot.statsbomb_xg), 3) as avg_xg_per_shot,
        -- מרחק הבעיטה הממוצע (גיאומטריה)
        ROUND(AVG(
            SQRT(POW(120 - location[1], 2) + POW(40 - location[2], 2))
        ), 1) as avg_shot_distance
    FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
    WHERE type.name = 'Shot'
    GROUP BY team.name
    HAVING total_shots > 30
    ORDER BY avg_xg_per_shot DESC
    LIMIT 707 --שבע פעמים מיכאל
""").df().to_sql("shot_strategy", sqlite_con, index=False)

## ============================================================
# 3. xG Performance
# Analysis: evaluates player finishing by comparing actual goals
# to expected goals (xG), highlighting overperformance.
# ============================================================
log("Processing Q3: xG Performance...")
con.sql(f"""
 SELECT 
    player.name as player_name,
    team.name as team_name,
    COUNT(*) as total_shots,
    COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) as actual_goals,
    ROUND(SUM(shot.statsbomb_xg), 2) as expected_goals,
    ROUND(
        COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) - SUM(shot.statsbomb_xg),
        2
    ) as performance_delta
FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
WHERE type.name = 'Shot'
GROUP BY player.name, team.name
HAVING COUNT(*) >= 5
ORDER BY performance_delta DESC
""").df().to_sql("player_xg_performance", sqlite_con, index=False)

# ============================================================
# 4. Aggressive Matches
# Analysis: ranks team-match performances by number of fouls
# using a window function to identify the most physical games.
# ============================================================
log("Processing Q4: Aggressive Matches...")
con.sql(f"""
    WITH match_fouls AS (
        SELECT 
            match_date, team.name as team, COUNT(*) as foul_count
        FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
        WHERE type.name = 'Foul Committed'
        GROUP BY match_date, team.name
    )
    SELECT 
        match_date, team, foul_count,
        RANK() OVER (ORDER BY foul_count DESC) as violence_rank
    FROM match_fouls
    LIMIT 15
""").df().to_sql("aggressive_matches", sqlite_con, index=False)

# ============================================================
# 5. Long Range Goals
# Analysis: extracts goals scored from extreme distances,
# identifying rare, low-probability scoring events.
# ============================================================
log("Processing Q5: Long Range Goals...")
con.sql(f"""
    SELECT 
        player.name as player_name,
        team.name as team_name,
        match_date,
        minute,
        ROUND(SQRT(POW(120 - location[1], 2) + POW(40 - location[2], 2)), 1) as shot_distance_yards
    FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
    WHERE type.name = 'Shot' 
      AND shot.outcome.name = 'Goal'
    ORDER BY shot_distance_yards DESC
    LIMIT 10
""").df().to_sql("long_range_goals", sqlite_con, index=False)

# ============================================================
# 6.Conversion Rate
# Analysis: measures team efficiency by computing shot-to-goal
# conversion rates, focusing on clinical finishing.
# ============================================================
log("Processing Q6: Conversion Rate...")
con.sql(f"""
    SELECT 
        team.name as team_name,
        COUNT(*) as total_shots,
        COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) as total_goals,
        ROUND((COUNT(CASE WHEN shot.outcome.name = 'Goal' THEN 1 END) * 100.0 / COUNT(*)), 1) as conversion_rate_pct
    FROM read_parquet('{PARQUET_PATTERN}', hive_partitioning=1)
    WHERE type.name = 'Shot'
    GROUP BY team.name
    HAVING total_shots > 30
    ORDER BY conversion_rate_pct DESC
    LIMIT 10
""").df().to_sql("team_efficiency", sqlite_con, index=False)

sqlite_con.close()
con.close()
log(f"SUCCESS! DB created at: {GOLD_DB_PATH}")