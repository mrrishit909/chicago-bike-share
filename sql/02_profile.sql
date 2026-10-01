-- Data-quality profile: what the raw file contains and what each cleaning rule removed.
-- One row per check, so the whole profile reads as a small table.
WITH raw AS (
    SELECT ride_id, member_casual, started_at,
           ROUND((julianday(ended_at) - julianday(started_at)) * 86400000) / 60000.0 AS dur,   -- exact ms -> minutes
           ROW_NUMBER() OVER (PARTITION BY ride_id ORDER BY started_at) AS copy_no
    FROM trips_raw
)
SELECT 'Raw rides'                                   AS check_name, COUNT(*) AS rides FROM raw
UNION ALL SELECT 'Duplicate ride_id (extra copies)',  COUNT(*) FROM raw WHERE copy_no > 1
UNION ALL SELECT 'Under 1 minute',                    COUNT(*) FROM raw WHERE copy_no = 1 AND dur < 1
UNION ALL SELECT 'Over 24 hours',                     COUNT(*) FROM raw WHERE copy_no = 1 AND dur > 1440
UNION ALL SELECT 'Missing or odd rider type',         COUNT(*) FROM raw WHERE copy_no = 1 AND dur BETWEEN 1 AND 1440
                                                                          AND (member_casual IS NULL OR member_casual NOT IN ('member', 'casual'))
UNION ALL SELECT 'Started outside Sep 2025 - Aug 2026', COUNT(*) FROM raw WHERE copy_no = 1 AND dur BETWEEN 1 AND 1440
                                                       AND member_casual IN ('member', 'casual')
                                                       AND (started_at < '2025-09-01' OR started_at >= '2026-09-01')
UNION ALL SELECT 'Clean rides (kept)',                COUNT(*) FROM trips
UNION ALL SELECT 'Clean rides with no start station', COUNT(*) FROM trips WHERE start_station_name IS NULL
UNION ALL SELECT 'Clean rides with no end station',   COUNT(*) FROM trips WHERE end_station_name IS NULL;
