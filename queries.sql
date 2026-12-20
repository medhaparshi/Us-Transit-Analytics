-- 1. Full-year ridership and year-over-year % change (2018-2025)
WITH yearly AS (
    SELECT year, SUM(UPT) / 1e9 AS billions_upt
    FROM ridership
    WHERE year BETWEEN 2018 AND 2025
    GROUP BY year
)
SELECT
    year,
    ROUND(billions_upt, 2) AS billions_upt,
    ROUND(
        (billions_upt - LAG(billions_upt) OVER (ORDER BY year))
        / LAG(billions_upt) OVER (ORDER BY year) * 100, 1
    ) AS yoy_pct
FROM yearly
ORDER BY year;

-- 2. Like-for-like January-October comparison across years
SELECT
    year,
    ROUND(SUM(UPT) / 1e9, 2) AS jan_oct_billions_upt
FROM ridership
WHERE month <= 10 AND year IN (2019, 2020, 2023, 2024, 2025, 2026)
GROUP BY year
ORDER BY year;

-- 3. 2025 major modes (>=50M trips): total volume and trips per revenue hour
SELECT
    Mode,
    "3 Mode" AS broad_mode,
    ROUND(SUM(UPT) / 1e9, 2) AS billions_upt_2025,
    ROUND(SUM(UPT) * 1.0 / NULLIF(SUM(VRH), 0), 1) AS trips_per_vrh
FROM ridership
WHERE year = 2025 AND VRH > 0
GROUP BY Mode, "3 Mode"
HAVING SUM(UPT) >= 50000000
ORDER BY billions_upt_2025 DESC;

-- 4. State recovery from 2019 to 2025 (for states with >=10M trips in 2019)
WITH s19 AS (
    SELECT State, SUM(UPT) AS upt_2019
    FROM ridership
    WHERE year = 2019
    GROUP BY State
    HAVING SUM(UPT) >= 10000000
),
s25 AS (
    SELECT State, SUM(UPT) AS upt_2025
    FROM ridership
    WHERE year = 2025
    GROUP BY State
)
SELECT
    s19.State,
    ROUND(s19.upt_2019 / 1e6, 1) AS m_trips_2019,
    ROUND(s25.upt_2025 / 1e6, 1) AS m_trips_2025,
    ROUND((s25.upt_2025 - s19.upt_2019) * 100.0 / s19.upt_2019, 1) AS pct_change_2019_2025
FROM s19
JOIN s25 ON s19.State = s25.State
ORDER BY pct_change_2019_2025 DESC;