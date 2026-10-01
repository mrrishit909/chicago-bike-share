-- Q4. Where do casual riders start? Top 15 stations by casual rides (stations with 1,000+ rides in the year),
-- with the casual share there. High-volume, high-share stations are where a membership campaign would go.
WITH by_station AS (
    SELECT start_station_name AS station,
           COUNT(*)                      AS rides,
           SUM(member_casual = 'casual') AS casual_rides
    FROM trips
    WHERE start_station_name IS NOT NULL
    GROUP BY start_station_name
    HAVING COUNT(*) >= 1000
)
SELECT RANK() OVER (ORDER BY casual_rides DESC)  AS rank,
       station,
       casual_rides,
       rides,
       ROUND(100.0 * casual_rides / rides, 1)    AS casual_share_pct
FROM by_station
ORDER BY casual_rides DESC
LIMIT 15;
