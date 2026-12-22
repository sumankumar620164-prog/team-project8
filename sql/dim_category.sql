-- Dimension table of ticket categories/issues; grain: one row per unique issue/category.


CREATE OR REPLACE TABLE dim_category AS
SELECT
    ROW_NUMBER() OVER (ORDER BY TRIM(ISSUE)) AS category_id,
    TRIM(ISSUE) AS category_name
FROM (
    SELECT DISTINCT ISSUE
    FROM raw_tickets
    WHERE ISSUE IS NOT NULL AND TRIM(ISSUE) <> ''
) t;