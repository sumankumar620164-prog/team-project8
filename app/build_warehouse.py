from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_DIR / "sql"
DB_PATH = PROJECT_DIR / "civicpulse.duckdb"

SQL_FILES = [
    "dim_category.sql",
    "fact_tickets.sql",
    "daily_tickets.sql",
]

con = duckdb.connect(str(DB_PATH))

tables = {
    row[0]
    for row in con.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main'"
    ).fetchall()
}
if "raw_tickets" not in tables and "tickets" in tables:
    con.execute("CREATE OR REPLACE VIEW raw_tickets AS SELECT * FROM tickets")

try:
    for filename in SQL_FILES:
        sql_path = SQL_DIR / filename
        if not sql_path.exists():
            raise FileNotFoundError(f"Missing SQL file: {sql_path}")
        sql_text = sql_path.read_text(encoding="utf-8")
        con.execute(sql_text)
        print("Built:", filename)
finally:
    con.close()