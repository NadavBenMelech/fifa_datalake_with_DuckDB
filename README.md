Markdown
# FIFA World Cup Data Lake with DuckDB

A high performance data engineering pipeline that transforms raw, semi structured FIFA World Cup event data into a highly optimized, partitioned columnar Data Lake using **DuckDB** and **Parquet**. This project demonstrates end-to-end data ingestion, localized partitioning strategy, and pure SQL Exploratory Data Analysis (EDA) without relying on traditional in memory data frameworks like Pandas.

---

## Architecture & Pipeline Overview

The project is divided into two primary phases:
1. **Data Lake Architecture (Phase B):** Ingesting complex, nested raw JSON datasets, filtering by specific competition parameters, and writing structured, partitioned Parquet files.
2. **SQL-Native EDA (Phase C):** Running analytical and structural queries directly on the top of the Parquet-backed Data Lake using embedded SQL.

[Raw JSON Analytics Data]
│
▼ (Filter: 'FIFA World Cup')
[DuckDB Ingestion Engine]
│
▼ (Time-based Partitioning)
[Parquet Data Lake Directory] (Split by Year/Month)
│
▼
[Pure SQL Exploratory Data Analysis]


---

## Repository Structure

* `part_B_create_full_datalake.py` - Core ETL script that processes raw JSON data, filters for FIFA World Cup matches/events, and creates the production grade Data Lake.
* `part_B_create_sample_datalake.py` - Synthesizes a balanced, lightweight sample Data Lake from the full dataset for testing and evaluation purposes.
* `part_C_basic_info.py` - Analytical suite that connects to the Data Lake and performs native SQL driven Exploratory Data Analysis (EDA).
* `sample_datalake.ducklake/` - The generated sample storage directory containing partitioned Parquet files.
* `README.md` - Project documentation and analysis summary.

---

## Phase B: Data Lake Ingestion & Partitioning

### Data Source
The pipeline processes data from the **StatsBomb Open Data** ecosystem, utilizing two core relational entities:
* `matches` directory: Contains metadata surrounding historical football matches.
* `events` directory: Contains granular, event by event timelines (passes, shots, positions) for each match.

### Ingestion Pipeline Logic
1.  **Extraction:** Scans and loads semi structured raw JSON match logs.
2.  **Transformation & Filtering:** Filters datasets explicitly where `competition_name = 'FIFA World Cup'`. It then resolves relationships to map relevant event timelines to their corresponding match profiles.
3.  **Loading & Partitioning:** Exports records into a highly optimized compressed Parquet layout. Storage is optimized using a strict multi-level partitioning scheme based on time:
    $$\text{Target Path} = \text{\texttt{year\_part}}=\langle\text{Year}\rangle/\text{\texttt{month\_part}}=\langle\text{Month}\rangle/$$

### Data Distribution Layout
The target directory efficiently groups events dynamically by tournament dates. Example partitions include:
* `year_part=1958/month_part=6`
* `year_part=1970/month_part=6`
* `year_part=2018/month_part=7`
* `year_part=2022/month_part=12`

---

## Phase C: Exploratory Data Analysis (EDA) via Pure SQL

Data verification, structural profiling, and semantic checks are performed entirely using embedded SQL queries running over the Parquet files.

### Dataset Profile Metrics
* **Total Record Count:** 524,490 distinct match events.
* **Feature Columns:** 47 schema attributes tracking dimensional information.

### Core Schema Definition (Truncated Sample)

| Column Name | Data Type | Nullable | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | YES | Unique event identifier |
| `index` | BIGINT | YES | Event sequence order within the match |
| `period` | BIGINT | YES | Match half identifier |
| `timestamp` | TIME | YES | Exact structural match clock time |
| `type` | STRUCT | YES | Nested event classification (ID, Name) |
| `possession_team` | STRUCT | YES | Nested team metrics holding current possession |
| `year_part` | BIGINT | YES | *Partition Column* - Tournament Year |
| `month_part` | BIGINT | YES | *Partition Column* - Tournament Month |

### Volumetric Distribution by Tournament Year
1958: 7,341 events      1974: 19,259 events     2018: 227,849 events
1962: 3,754 events      1986: 8,466 events      2022: 234,652 events
1970: 20,029 events     1990: 3,140 events


### Top 10 Most Frequent Event Classifications
1. **Pass:** 147,734
2. **Ball Receipt:** 137,775
3. **Carry:** 117,991
4. **Pressure:** 45,213
5. **Ball Recovery:** 13,701
6. **Duel:** 8,807
7. **Clearance:** 5,631
8. **Block:** 5,198
9. **Dribble:** 4,958
10. **Goal Keeper:** 4,614

---

## Getting Started & Execution

### Prerequisites
Ensure you have the required dependencies installed:
```bash
pip install duckdb
Running the Pipeline
Clone the target repository containing the raw StatsBomb structured open data.

Initialize and construct the master Data Lake:

Bash
python part_B_create_full_datalake.py
Generate the distributed balanced evaluation sample:

Bash
python part_B_create_sample_datalake.py
Execute the SQL analytics suite:

Bash
python part_C_basic_info.py
Note: You can toggle the query execution context between the full production Data Lake or the sample evaluation lake by adjusting the USE_SAMPLE boolean flag on line 20 inside part_C_basic_info.py.
