-- Q2a. When in the day? Each hour's share of that rider type's rides, so the two shapes compare directly.
SELECT start_hour,
       member_casual AS rider_type,
       COUNT(*) AS rides,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY member_casual), 2) AS pct_of_type
FROM trips
GROUP BY start_hour, member_casual
ORDER BY start_hour, rider_type;
