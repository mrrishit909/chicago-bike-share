-- Q3. Seasonality: rides per month, casual share, and month-over-month change (LAG).
WITH monthly AS (
    SELECT month,
           COUNT(*)                      AS rides,
           SUM(member_casual = 'casual') AS casual_rides
    FROM trips
    GROUP BY month
)
SELECT month,
       rides,
       casual_rides,
       ROUND(100.0 * casual_rides / rides, 1)                                  AS casual_share_pct,
       ROUND(100.0 * (rides - LAG(rides) OVER (ORDER BY month)) / LAG(rides) OVER (ORDER BY month), 1) AS mom_change_pct
FROM monthly
ORDER BY month;
