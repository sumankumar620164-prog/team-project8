from pathlib import Path
from datetime import datetime
import pandas as pd
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR.parent / "TB_tickets_Nov25_Oct26"
DB_PATH = PROJECT_DIR / "civicpulse_loader.duckdb"

if not DATA_DIR.exists():
    raise FileNotFoundError(f"Data folder not found: {DATA_DIR}")

csv_files = sorted(
    f for f in DATA_DIR.glob("TB_tickets_*.csv")
    if f.name != "TB_tickets_targets.csv"
)

con = duckdb.connect(str(DB_PATH))
con.execute("""
CREATE TABLE IF NOT EXISTS raw_tickets (
    TICKET_ID VARCHAR,
    CREATED VARCHAR,
    CLOSED VARCHAR,
    ISSUE VARCHAR,
    AREA VARCHAR,
    STATE VARCHAR,
    VIA VARCHAR,
    CUST_ID VARCHAR,
    PLAN VARCHAR,
    source_file VARCHAR
)
""")

expected_columns = [
    "TICKET_ID", "CREATED", "CLOSED", "ISSUE",
    "AREA", "STATE", "VIA", "CUST_NAME",
    "PHONE", "CUST_ID", "PLAN"
]

con.execute("""
CREATE TABLE IF NOT EXISTS run_log (
    source_file VARCHAR,
    rows_read INTEGER,
    rows_loaded INTEGER,
    rows_set_aside INTEGER,
    run_time TIMESTAMP
)
""")
for file in csv_files:
    check_cursor = con.cursor()
    already_loaded = check_cursor.execute(
        "SELECT COUNT(*) FROM run_log WHERE source_file = ?",
        [file.name]
    ).fetchone()[0]
    check_cursor.close()

        # Validate CSV structure before loading
    missing_columns = set(expected_columns) - set(df.columns)
    unexpected_columns = set(df.columns) - set(expected_columns)

    if missing_columns or unexpected_columns:
        print(f"Invalid CSV structure: {file.name}")
        print("Missing columns:", sorted(missing_columns))
        print("Unexpected columns:", sorted(unexpected_columns))
        continue

    if df.empty:
        print(f"Empty CSV file, skipping: {file.name}")
        continue

    df = pd.read_csv(file, dtype=str)

    if list(df.columns) != expected_columns:
        print("Column mismatch, skipping:", file.name)
        continue
    # Remove personal information before loading into DuckDB
    df = df.drop(columns=["CUST_NAME", "PHONE"])

    con.register("monthly_df", df)

    try:
        con.execute("BEGIN TRANSACTION")

        con.execute("""
    INSERT INTO raw_tickets (
       TICKET_ID, CREATED, CLOSED, ISSUE, AREA,
       STATE, VIA, CUST_ID, PLAN,
       source_file
    )
    SELECT
       TICKET_ID, CREATED, CLOSED, ISSUE, AREA,
       STATE, VIA, CUST_ID, PLAN,
       ?
    FROM monthly_df
""", [file.name])

        con.execute("""
            INSERT INTO run_log
            VALUES (?, ?, ?, ?, ?)
        """, [
            file.name,
            len(df),
            len(df),
            0,
            datetime.now()
        ])

        con.execute("COMMIT")
        print("Loaded:", file.name, "Rows:", len(df))

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.unregister("monthly_df")

print("Loading process finished.")
print("Total database rows:",
      con.execute("SELECT COUNT(*) FROM raw_tickets").fetchone()[0])

con.close()