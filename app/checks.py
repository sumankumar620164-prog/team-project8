from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "civicpulse_loader.duckdb"

con = duckdb.connect(str(DB_PATH))

# Create or extend rejects table without deleting old records.
con.execute("""
CREATE TABLE IF NOT EXISTS rejects (
    source_file VARCHAR,
    ticket_id VARCHAR,
    reason_code VARCHAR,
    reason_detail VARCHAR,
    rejected_at TIMESTAMP
)
""")

existing = [
    row[0] for row in con.execute(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_name = 'rejects'"
    ).fetchall()
]

if "row_number" not in existing:
    con.execute("ALTER TABLE rejects ADD COLUMN row_number BIGINT")

if "raw_row_summary" not in existing:
    con.execute("ALTER TABLE rejects ADD COLUMN raw_row_summary VARCHAR")

# Prepare rows and identify validation failures.
con.execute("DROP TABLE IF EXISTS check_results")

con.execute("""
CREATE TEMP TABLE check_results AS
WITH parsed AS (
    SELECT
        ROW_NUMBER() OVER (
            PARTITION BY source_file ORDER BY TICKET_ID, CREATED, ISSUE
        ) AS row_number,
        *,
        COALESCE(
            TRY_CAST(CREATED AS TIMESTAMP),
            TRY_STRPTIME(CREATED, '%d-%m-%Y %H:%M'),
            TRY_STRPTIME(CREATED, '%d-%m-%Y %H:%M:%S')
        ) AS created_dt,
        COALESCE(
            TRY_CAST(CLOSED AS TIMESTAMP),
            TRY_STRPTIME(CLOSED, '%d-%m-%Y %H:%M'),
            TRY_STRPTIME(CLOSED, '%d-%m-%Y %H:%M:%S')
        ) AS closed_dt
    FROM raw_tickets
),
flagged AS (
    SELECT *,
        CASE
            WHEN TICKET_ID IS NULL OR TRIM(TICKET_ID) = ''
              OR CREATED IS NULL OR TRIM(CREATED) = ''
              OR ISSUE IS NULL OR TRIM(ISSUE) = ''
                THEN 'MISSING_REQUIRED_FIELD'
            WHEN created_dt IS NULL
              OR (CLOSED IS NOT NULL AND TRIM(CLOSED) <> ''
                  AND closed_dt IS NULL)
                THEN 'INVALID_TIMESTAMP'
            WHEN closed_dt IS NOT NULL AND created_dt IS NOT NULL
              AND closed_dt < created_dt
                THEN 'CLOSED_BEFORE_CREATED'
            WHEN UPPER(COALESCE(ISSUE, '')) LIKE '%TEST%'
                THEN 'TEST_ROW'
            WHEN UPPER(COALESCE(ISSUE, '')) LIKE '%INSTALL%'
              OR UPPER(COALESCE(ISSUE, '')) LIKE '%BILLING%'
                THEN 'OUT_OF_SCOPE_TICKET'
            ELSE NULL
        END AS reason_code
    FROM parsed
)
SELECT * FROM flagged
""")

# Save rows that fail checks.
# Save rejected rows without inserting duplicates.
con.execute("""
INSERT INTO rejects (
    source_file, ticket_id, reason_code,
    reason_detail, rejected_at, row_number, raw_row_summary
)
SELECT
    cr.source_file,
    cr.TICKET_ID,
    cr.reason_code,
    'Failed validation check',
    CURRENT_TIMESTAMP,
    cr.row_number,
    'ISSUE=' || COALESCE(cr.ISSUE, '') ||
    '; AREA=' || COALESCE(cr.AREA, '') ||
    '; STATE=' || COALESCE(cr.STATE, '')
FROM check_results cr
WHERE cr.reason_code IS NOT NULL
AND NOT EXISTS (
    SELECT 1
    FROM rejects r
    WHERE r.source_file = cr.source_file
      AND r.row_number = cr.row_number
      AND r.reason_code = cr.reason_code
)
);
""")

con.execute("""
    UPDATE run_log
    SET rows_set_aside = (
        SELECT COUNT(*)
        FROM rejects r
        WHERE r.source_file = run_log.source_file
    )
""")

con.execute("""
    UPDATE run_log
    SET rows_loaded = rows_read - rows_set_aside
""")
print("\nVALIDATION SUMMARY:")
print(con.execute("""
    SELECT reason_code, COUNT(*)
    FROM check_results
    WHERE reason_code IS NOT NULL
    GROUP BY reason_code
    ORDER BY reason_code
""").fetchall())

print("\nREJECTED ROWS BY FILE:")
print(con.execute("""
    SELECT source_file, COUNT(DISTINCT row_number)
    FROM rejects
    GROUP BY source_file
    ORDER BY source_file
""").fetchall())

print("\nTOTAL RAW ROWS:")
print(con.execute("SELECT COUNT(*) FROM raw_tickets").fetchone()[0])

print("\nTOTAL REJECT RECORDS:")
print(con.execute("SELECT COUNT(*) FROM rejects").fetchone()[0])

con.close()