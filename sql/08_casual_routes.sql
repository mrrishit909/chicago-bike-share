-- Q5. The most common casual-rider routes (start -> end station), round trips included.
SELECT start_station_name                                   AS from_station,
       end_station_name                                     AS to_station,
       CASE WHEN start_station_name = end_station_name THEN 'yes' ELSE 'no' END AS round_trip,
       COUNT(*)                                             AS casual_rides,
       ROUND(AVG(duration_min), 1)                          AS avg_min
FROM trips
WHERE member_casual = 'casual'
  AND start_station_name IS NOT NULL AND end_station_name IS NOT NULL
GROUP BY start_station_name, end_station_name
ORDER BY casual_rides DESC
LIMIT 10;
