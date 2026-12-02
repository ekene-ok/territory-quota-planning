-- Estimated potential per rep in each region, and the rep count that would give every rep the company average
WITH r AS (SELECT region, COUNT(*) AS reps FROM reps GROUP BY region),
     p AS (SELECT region, SUM(estimated_potential) AS potential FROM areas GROUP BY region)
SELECT p.region,
       r.reps,
       ROUND(p.potential / r.reps)                                                     AS potential_per_rep,
       ROUND(p.potential / (SELECT SUM(potential) FROM p) * (SELECT SUM(reps) FROM r), 1) AS reps_at_company_average
FROM p JOIN r USING (region)
ORDER BY potential_per_rep DESC;
