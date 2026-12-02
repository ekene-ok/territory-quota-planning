-- Today's territories were drawn on account counts: how evenly that spread accounts against potential and bookings
SELECT ROUND(MAX(accounts) * 1.0 / MIN(accounts), 2)                       AS most_to_fewest_accounts,
       ROUND(MAX(estimated_potential) / MIN(estimated_potential), 2)       AS richest_to_poorest_potential,
       ROUND(MAX(last_year_bookings) / MIN(last_year_bookings), 2)         AS highest_to_lowest_bookings
FROM territories_today;
