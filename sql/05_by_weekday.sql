-- Q2b. Which days? Share of each rider type's rides by day of week (0 = Sunday).
SELECT weekday,
       CASE weekday WHEN 0 THEN 'Sun' WHEN 1 THEN 'Mon' WHEN 2 THEN 'Tue' WHEN 3 THEN 'Wed'
                    WHEN 4 THEN 'Thu' WHEN 5 THEN 'Fri' ELSE 'Sat' END AS day,
       SUM(member_casual = 'member') AS member_rides,
       SUM(member_casual = 'casual') AS casual_rides,
       ROUND(100.0 * SUM(member_casual = 'member') / SUM(SUM(member_casual = 'member')) OVER (), 1) AS member_pct,
       ROUND(100.0 * SUM(member_casual = 'casual') / SUM(SUM(member_casual = 'casual')) OVER (), 1) AS casual_pct
FROM trips
GROUP BY weekday
ORDER BY weekday;
