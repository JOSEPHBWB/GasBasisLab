-- Check coverage and join keys before aggregating the frozen snapshot.
WITH expected_months AS (
    SELECT strftime(month, '%Y-%m') AS month
    FROM generate_series(DATE '2024-01-01', DATE '2026-09-01', INTERVAL '1 month') AS t(month)
), expected_quarters AS (
    SELECT DISTINCT substr(month, 1, 4) || ' Q' ||
        CAST(quarter(CAST(month || '-01' AS DATE)) AS VARCHAR) AS quarter
    FROM expected_months
)
SELECT
    (SELECT COUNT(*) FROM expected_months e LEFT JOIN monthly_raw m USING (month)
        WHERE m.month IS NULL) AS missing_months,
    (SELECT COUNT(*) FROM monthly_raw m LEFT JOIN expected_months e USING (month)
        WHERE e.month IS NULL) AS unexpected_months,
    (SELECT COUNT(*) FROM (SELECT month FROM monthly_raw GROUP BY month HAVING COUNT(*) > 1))
        AS duplicate_months,
    (SELECT COUNT(*) FROM monthly_raw WHERE TRY_CAST(hh AS DECIMAL(18, 2)) IS NULL
        OR (NULLIF(aeco, '') IS NOT NULL AND TRY_CAST(aeco AS DECIMAL(18, 2)) IS NULL))
        AS invalid_monthly_prices,
    (SELECT COUNT(*) FROM expected_quarters e LEFT JOIN peyto_raw p USING (quarter)
        WHERE p.quarter IS NULL) AS missing_quarters,
    (SELECT COUNT(*) FROM peyto_raw p LEFT JOIN expected_quarters e USING (quarter)
        WHERE e.quarter IS NULL) AS unexpected_quarters,
    (SELECT COUNT(*) FROM (SELECT quarter FROM peyto_raw GROUP BY quarter HAVING COUNT(*) > 1))
        AS duplicate_quarters,
    (SELECT COUNT(*) FROM peyto_raw WHERE TRY_CAST(fiveA AS DECIMAL(18, 6)) IS NULL
        OR TRY_CAST(sevenA AS DECIMAL(18, 6)) IS NULL
        OR TRY_CAST(last_day AS DECIMAL(18, 6)) IS NULL
        OR TRY_CAST(cad_per_usd AS DECIMAL(18, 6)) IS NULL
        OR TRY_CAST(cad_per_usd AS DECIMAL(18, 6)) <= 0) AS invalid_quarterly_prices;
