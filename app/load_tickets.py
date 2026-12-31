from pathlib import Path
import duckdb

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "TB_tickets_Nov25_Oct26"
DB_PATH = Path(__file__).resolve().parent.parent / "civicpulse.duckdb"

def load_tickets(files=None, db_path=DB_PATH):
    if files is None:
        files = sorted(p.name for p in DATA_DIR.glob("TB_tickets_202*.csv"))

    con = duckdb.connect(str(db_path))
    con.execute("""
    CREATE TABLE IF NOT EXISTS run_log (
        source_file VARCHAR PRIMARY KEY,
        rows_read BIGINT,
        rows_loaded BIGINT
    );
    """)
    con.execute("""
    CREATE TABLE IF NOT EXISTS stage_tickets (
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
    );
    """)

    for fname in files:
        already = con.execute(
            "SELECT COUNT(*) FROM run_log WHERE source_file = ?",
            [fname]
        ).fetchone()[0]
        if already:
            continue

        csv_path = DATA_DIR / fname
        before_cnt = con.execute("SELECT COUNT(*) FROM stage_tickets").fetchone()[0]
        con.execute(f"""
            INSERT INTO stage_tickets
            SELECT
                TICKET_ID,
                CREATED,
                CLOSED,
                ISSUE,
                AREA,
                STATE,
                VIA,
                CUST_ID,
                PLAN,
                '{fname}' AS source_file
            FROM read_csv_auto('{csv_path.as_posix()}', HEADER=TRUE);
        """)
        after_cnt = con.execute("SELECT COUNT(*) FROM stage_tickets").fetchone()[0]
        read_cnt = after_cnt - before_cnt
        con.execute(
            "INSERT INTO run_log (source_file, rows_read, rows_loaded) VALUES (?, ?, ?)",
            [fname, read_cnt, read_cnt]
        )

    con.execute("""
    CREATE OR REPLACE TABLE tickets AS
    SELECT
        TICKET_ID,
        CREATED,
        CLOSED,
        ISSUE,
        AREA,
        STATE,
        VIA,
        CUST_ID,
        PLAN
    FROM (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY TICKET_ID
                ORDER BY
                    CLOSED NULLS LAST,
                    CREATED NULLS LAST,
                    COALESCE(VIA, ''),
                    COALESCE(STATE, ''),
                    COALESCE(ISSUE, ''),
                    COALESCE(AREA, ''),
                    COALESCE(CUST_ID, ''),
                    COALESCE(PLAN, '')
            ) AS rn
        FROM stage_tickets
        WHERE TICKET_ID IS NOT NULL
    )
    WHERE rn = 1;
    """)

    summary = {
        "log_count": con.execute("SELECT COUNT(*) FROM run_log").fetchone()[0],
        "row_count": con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0],
        "dup_key_rows": con.execute("""
            SELECT COUNT(*) FROM (
                SELECT TICKET_ID FROM tickets GROUP BY TICKET_ID HAVING COUNT(*) > 1
            )
        """).fetchone()[0],
    }
    con.close()
    return summary

if __name__ == "__main__":
    print(load_tickets())