-- Each rep's territory today: accounts, estimated potential, selling hours needed and last year's bookings
SELECT a.region,
       a.current_rep                                   AS rep,
       COUNT(*)                                        AS areas,
       SUM(a.accounts)                                 AS accounts,
       SUM(a.estimated_potential)                      AS estimated_potential,
       SUM(a.hours_needed)                             AS hours_needed,
       (SELECT SUM(last_year_bookings) FROM accounts c WHERE c.current_rep = a.current_rep) AS last_year_bookings
FROM areas a
GROUP BY a.region, a.current_rep
ORDER BY a.region, rep;
