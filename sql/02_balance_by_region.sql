-- How far apart reps' territories are within each region, today and after rebalancing
-- (richest territory's estimated potential divided by the poorest's)
WITH today AS (
    SELECT region, current_rep AS rep, SUM(estimated_potential) AS potential FROM assignment GROUP BY ALL
), redrawn AS (
    SELECT region, new_rep AS rep, SUM(estimated_potential) AS potential FROM assignment GROUP BY ALL
), moved AS (
    SELECT region, SUM(CASE WHEN current_rep <> new_rep THEN accounts ELSE 0 END) AS accounts_moved,
           SUM(accounts) AS accounts
    FROM assignment GROUP BY region
)
SELECT t.region,
       ROUND(MAX(t.potential) / MIN(t.potential), 2)                       AS richest_to_poorest_today,
       ROUND((SELECT MAX(potential) / MIN(potential) FROM redrawn r WHERE r.region = t.region), 2) AS richest_to_poorest_redrawn,
       ANY_VALUE(m.accounts_moved)                                         AS accounts_moved,
       ROUND(ANY_VALUE(m.accounts_moved) * 1.0 / ANY_VALUE(m.accounts), 3) AS share_of_accounts_moved
FROM today t JOIN moved m USING (region)
GROUP BY t.region
ORDER BY richest_to_poorest_today DESC;
