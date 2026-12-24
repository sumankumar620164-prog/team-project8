-- Daily summary table of ticket volume and closure metrics; grain: one row per calendar day.


CREATE OR REPLACE TABLE daily_tickets AS
SELECT
    CAST(created_at AS DATE) AS ticket_date,
    COUNT(*) AS tickets_created,
    COUNT(closed_at) AS tickets_closed,
    COUNT(*) - COUNT(closed_at) AS open_tickets
FROM fact_tickets
WHERE created_at IS NOT NULL
GROUP BY CAST(created_at AS DATE)
ORDER BY ticket_date;