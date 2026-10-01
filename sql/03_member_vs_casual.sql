-- Q1. How differently do members and casual riders ride?
-- Median duration uses window functions (SQLite has no MEDIAN): number the rides by duration within
-- each rider type and average the middle one (odd count) or two (even count).
WITH ranked AS (
    SELECT member_casual, duration_min,
           ROW_NUMBER() OVER (PARTITION BY member_casual ORDER BY duration_min) AS rn,
           COUNT(*)     OVER (PARTITION BY member_casual)                       AS n
    FROM trips
),
medians AS (
    SELECT member_casual, ROUND(AVG(duration_min), 1) AS median_min
    FROM ranked
    WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY member_casual
)
SELECT t.member_casual                                                   AS rider_type,
       COUNT(*)                                                          AS rides,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)                AS share_pct,
       m.median_min,
       ROUND(AVG(t.duration_min), 1)                                     AS avg_min,
       ROUND(100.0 * AVG(t.weekday IN (0, 6)), 1)                        AS weekend_pct,
       ROUND(100.0 * AVG(t.rideable_type = 'electric_bike'), 1)          AS electric_pct,
       ROUND(100.0 * SUM(t.start_station_name = t.end_station_name)
             / SUM(t.start_station_name IS NOT NULL AND t.end_station_name IS NOT NULL), 1) AS round_trip_pct
FROM trips t JOIN medians m USING (member_casual)
GROUP BY t.member_casual
ORDER BY rides DESC;
