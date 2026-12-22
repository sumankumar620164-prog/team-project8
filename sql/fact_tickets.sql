-- Fact table of support tickets with resolution timing attributes; grain: one row per ticket.


CREATE OR REPLACE TABLE fact_tickets AS
SELECT
    r.TICKET_ID AS ticket_id,
    c.category_id,
    TRIM(r.AREA) AS area,
    TRIM(r.STATE) AS state,
    TRIM(r.VIA) AS via,
    COALESCE(
        TRY_CAST(r.CREATED AS TIMESTAMP),
        TRY_STRPTIME(r.CREATED, '%d-%m-%Y %H:%M'),
        TRY_STRPTIME(r.CREATED, '%d-%m-%Y %H:%M:%S')
    ) AS created_at,
    COALESCE(
        TRY_CAST(r.CLOSED AS TIMESTAMP),
        TRY_STRPTIME(r.CLOSED, '%d-%m-%Y %H:%M'),
        TRY_STRPTIME(r.CLOSED, '%d-%m-%Y %H:%M:%S')
    ) AS closed_at,
    CAST(NULL AS VARCHAR) AS source_file
FROM raw_tickets r
LEFT JOIN dim_category c
    ON TRIM(r.ISSUE) = c.category_name
WHERE r.TICKET_ID IS NOT NULL AND TRIM(r.TICKET_ID) <> '';