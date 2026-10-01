-- Q6. How long are rides? Share of each rider type's rides in duration bands.
SELECT CASE WHEN duration_min < 5  THEN '1  under 5 min'
            WHEN duration_min < 10 THEN '2  5-10 min'
            WHEN duration_min < 20 THEN '3  10-20 min'
            WHEN duration_min < 30 THEN '4  20-30 min'
            WHEN duration_min < 60 THEN '5  30-60 min'
            ELSE                        '6  60 min +' END AS band,
       ROUND(100.0 * SUM(member_casual = 'member') / SUM(SUM(member_casual = 'member')) OVER (), 1) AS member_pct,
       ROUND(100.0 * SUM(member_casual = 'casual') / SUM(SUM(member_casual = 'casual')) OVER (), 1) AS casual_pct
FROM trips
GROUP BY band
ORDER BY band;
