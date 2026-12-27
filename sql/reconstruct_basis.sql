-- GECF monthly AECO: a separate spot series. Missing observations stay NULL.
-- Chart estimates are intentionally not loaded into either pricing calculation.
CREATE TEMP VIEW monthly_basis AS
SELECT month, hh, NULLIF(aeco, '') AS aeco,
    CAST(NULLIF(aeco, '') AS DECIMAL(18, 2)) - CAST(hh AS DECIMAL(18, 2)) AS basis
FROM monthly_raw;

-- EIA monthly HH is equally weighted across the three months of each quarter.
-- Convert Peyto 5A/7A from CAD/GJ to USD/MMBtu before subtracting the matching benchmark.
CREATE TEMP VIEW quarterly_basis AS
WITH hh_quarter AS (
    SELECT substr(month, 1, 4) || ' Q' ||
        CAST(quarter(CAST(month || '-01' AS DATE)) AS VARCHAR) AS quarter,
        AVG(CAST(hh AS DECIMAL(18, 2))) AS hh
    FROM monthly_raw
    GROUP BY 1
    HAVING COUNT(*) = 3
), converted AS (
    SELECT p.quarter,
        CAST(p.fiveA AS DECIMAL(18, 6)) * 1.055056 / CAST(p.cad_per_usd AS DECIMAL(18, 6))
            AS fiveA_usd,
        CAST(p.sevenA AS DECIMAL(18, 6)) * 1.055056 / CAST(p.cad_per_usd AS DECIMAL(18, 6))
            AS sevenA_usd,
        h.hh,
        CAST(p.last_day AS DECIMAL(18, 6)) AS last_day
    FROM peyto_raw p JOIN hh_quarter h USING (quarter)
)
SELECT quarter, fiveA_usd, hh, fiveA_usd - hh AS spot,
    sevenA_usd, last_day, sevenA_usd - last_day AS settlement
FROM converted;

-- Attribute spot-basis changes to the two price legs; positive change = narrowing.
-- Use unrounded converted values rather than displayed three-decimal prices.
CREATE TEMP VIEW spot_yoy AS
WITH prior_year AS (
    SELECT *,
        LAG(fiveA_usd) OVER same_quarter AS previous_aeco,
        LAG(hh) OVER same_quarter AS previous_hh,
        LAG(spot) OVER same_quarter AS previous_spot
    FROM quarterly_basis
    WINDOW same_quarter AS (PARTITION BY right(quarter, 1) ORDER BY quarter)
)
SELECT quarter, spot - previous_spot AS basis_change,
    fiveA_usd - previous_aeco AS aeco_contribution,
    previous_hh - hh AS henry_hub_contribution,
    100.0 * (fiveA_usd - previous_aeco) / NULLIF(spot - previous_spot, 0) AS aeco_share_pct
FROM prior_year
WHERE previous_spot IS NOT NULL;
