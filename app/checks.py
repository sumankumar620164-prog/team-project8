from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "civicpulse_loader.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

print("\nISSUE TOP 20:")
issues = con.execute("""
    SELECT ISSUE, COUNT(*) AS total
    FROM raw_tickets
    GROUP BY ISSUE
    ORDER BY total DESC
    LIMIT 20
""").fetchall()
for row in issues:
    print(row)

print("\nAREA TOP 20:")
areas = con.execute("""
    SELECT AREA, COUNT(*) AS total
    FROM raw_tickets
    GROUP BY AREA
    ORDER BY total DESC
    LIMIT 20
""").fetchall()
for row in areas:
    print(row)

print("\nMISSING VALUES:")
missing = con.execute("""
    SELECT
        COUNT(*) FILTER (WHERE TICKET_ID IS NULL OR TRIM(TICKET_ID) = '') AS missing_ticket_id,
        COUNT(*) FILTER (WHERE CREATED IS NULL OR TRIM(CREATED) = '') AS missing_created,
        COUNT(*) FILTER (WHERE ISSUE IS NULL OR TRIM(ISSUE) = '') AS missing_issue,
        COUNT(*) FILTER (WHERE AREA IS NULL OR TRIM(AREA) = '') AS missing_area
    FROM raw_tickets
""").fetchone()
print(missing)
print("\nDATE FORMAT VALIDATION:")

date_check = con.execute("""
    WITH parsed AS (
        SELECT
            CREATED,
            CLOSED,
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
    )
    SELECT
        COUNT(*) FILTER (
            WHERE CREATED IS NULL OR TRIM(CREATED) = ''
               OR created_dt IS NULL
        ) AS invalid_created,
        COUNT(*) FILTER (
            WHERE CLOSED IS NOT NULL AND TRIM(CLOSED) <> ''
              AND closed_dt IS NULL
        ) AS invalid_closed,
        COUNT(*) FILTER (
            WHERE created_dt IS NOT NULL
              AND closed_dt IS NOT NULL
              AND closed_dt < created_dt
        ) AS closed_before_created
    FROM parsed
""").fetchone()

print("Invalid CREATED:", date_check[0])
print("Invalid CLOSED:", date_check[1])
print("Closed before created:", date_check[2])

print("\nSAMPLE CLOSED BEFORE CREATED:")

sample = con.execute("""
    WITH parsed AS (
        SELECT
            CREATED,
            CLOSED,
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
    )
    SELECT CREATED, CLOSED
    FROM parsed
    WHERE created_dt IS NOT NULL
      AND closed_dt IS NOT NULL
      AND closed_dt < created_dt
    LIMIT 10
""").fetchdf()

print(sample)
con.close()