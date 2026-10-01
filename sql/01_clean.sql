-- Build the clean `trips` table from `trips_raw`.
-- Cleaning rules (each one is counted in sql/02_profile.sql):
--   1. one row per ride_id (drop exact duplicates of the id, keeping the first)
--   2. duration between 1 minute and 24 hours: under 1 minute is a false start or re-dock,
--      over 24 hours is a lost/stolen bike or a system error, not a ride
--   3. rider type must be 'member' or 'casual'
--   4. the ride starts inside the year studied (Sep 2025 - Aug 2026); the September file
--      also holds rides that started late on Aug 31
-- Rides with no station name are KEPT (dockless e-bikes); station questions filter them out themselves.

DROP TABLE IF EXISTS trips;
CREATE TABLE trips AS
WITH first_of_id AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY ride_id ORDER BY started_at) AS copy_no
    FROM trips_raw
)
SELECT
    ride_id,
    rideable_type,
    member_casual,
    started_at,
    ended_at,
    ROUND(ROUND((julianday(ended_at) - julianday(started_at)) * 86400000) / 60000.0, 2) AS duration_min,
    CAST(strftime('%H', started_at) AS INTEGER)                    AS start_hour,
    CAST(strftime('%w', started_at) AS INTEGER)                    AS weekday,     -- 0 = Sunday
    strftime('%Y-%m', started_at)                                  AS month,
    start_station_name,
    end_station_name,
    start_lat, start_lng, end_lat, end_lng
FROM first_of_id
WHERE copy_no = 1
  -- whole milliseconds, not float minutes: a ride of exactly 60.000 s is 0.99999994 'minutes' in floating point
  AND ROUND((julianday(ended_at) - julianday(started_at)) * 86400000) BETWEEN 60000 AND 86400000
  AND member_casual IN ('member', 'casual')
  AND started_at >= '2025-09-01' AND started_at < '2026-09-01';

-- indexes for the questions that group or filter on these columns
CREATE INDEX idx_trips_type_month   ON trips (member_casual, month);
CREATE INDEX idx_trips_start_station ON trips (start_station_name, member_casual);
