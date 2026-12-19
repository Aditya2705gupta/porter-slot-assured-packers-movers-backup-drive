-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- "On time" = loading starts within 30 minutes of the booked slot. NULL start delay = cancelled move.

-- name: slot_outcomes_today
-- Today: how many moves start on time, late, or never, by city (ROLLUP adds the all-city row).
SELECT COALESCE(city, 'All cities') AS city,
       COUNT(*) AS moves,
       ROUND(100.0 * AVG((driver_showed = 0)::int), 1) AS driver_no_show_pct,
       ROUND(100.0 * AVG((COALESCE(today_start_delay_min, 9999) <= 30)::int), 1) AS on_time_pct,
       ROUND(100.0 * AVG((COALESCE(today_start_delay_min, 0) > 30)::int), 1) AS late_pct,
       ROUND(100.0 * AVG((today_start_delay_min IS NULL)::int), 1) AS cancelled_pct,
       ROUND(AVG(today_start_delay_min) FILTER (WHERE driver_showed = 0)) AS avg_wait_after_no_show_min
FROM bookings
GROUP BY ROLLUP (city)
ORDER BY (city IS NULL), moves DESC;

-- name: checkin_signal
-- Does a missed check-in warn us? No-show rate by check-in pattern.
SELECT CASE WHEN checkin_12h = 1 AND checkin_2h = 1 THEN 'Confirmed both'
            WHEN checkin_12h = 0 AND checkin_2h = 1 THEN 'Missed T-12h only'
            WHEN checkin_12h = 1 AND checkin_2h = 0 THEN 'Missed T-2h only'
            ELSE 'Missed both' END AS pattern,
       COUNT(*) AS moves,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_of_moves_pct,
       ROUND(100.0 * AVG((driver_showed = 0)::int), 1) AS no_show_pct,
       ROUND(100.0 * SUM((driver_showed = 0)::int) / SUM(SUM((driver_showed = 0)::int)) OVER (), 1) AS share_of_no_shows_pct
FROM bookings
GROUP BY 1
ORDER BY no_show_pct;

-- name: policy_compare
-- Replays every booking under three rules. A missed check-in starts a backup search at that moment
-- (T-12h = 720 min, T-2h = 120 min before the slot); the move starts with whoever reaches the door first.
WITH policies(policy, step) AS (
  VALUES ('Today', 1), ('T-2h check-in', 2), ('T-12h + T-2h check-ins', 3)
), flagged AS (
  SELECT p.policy, p.step, b.*,
         CASE WHEN p.step = 2 AND b.checkin_2h = 0 THEN 120
              WHEN p.step = 3 AND b.checkin_12h = 0 THEN 720
              WHEN p.step = 3 AND b.checkin_2h = 0 THEN 120 END AS lead_min
  FROM bookings b CROSS JOIN policies p
), outcome AS (
  SELECT *, CASE WHEN lead_min IS NULL THEN today_start_delay_min
                 ELSE LEAST(CASE WHEN driver_showed = 1 THEN driver_delay_min END,
                            GREATEST(0, backup_mins - lead_min)) END AS start_delay_min
  FROM flagged
)
SELECT policy,
       COUNT(*) AS moves,
       ROUND(100.0 * AVG((COALESCE(start_delay_min, 9999) <= 30)::int), 1) AS on_time_pct,
       ROUND(1000.0 * AVG((COALESCE(start_delay_min, 9999) > 30)::int), 1) AS stranded_per_1000,
       ROUND(1000.0 * AVG((lead_min IS NOT NULL)::int), 1) AS backups_per_1000,
       ROUND(1000.0 * AVG((lead_min IS NOT NULL AND driver_showed = 1)::int), 1) AS unneeded_backups_per_1000
FROM outcome
GROUP BY policy, step
ORDER BY step;

-- name: risk_bands
-- Rules-first risk score: does it pick out risky slots before any model is trained?
WITH scored AS (
  SELECT b.*, (CASE WHEN d.past_on_time_rate < 0.85 THEN 2 WHEN d.past_on_time_rate < 0.9 THEN 1 ELSE 0 END)
            + (CASE WHEN b.pickup_km > 15 THEN 1 ELSE 0 END)
            + (CASE WHEN b.slot_hour <= 8 THEN 1 ELSE 0 END) AS points
  FROM bookings b JOIN drivers d USING (driver_id)
)
SELECT CASE WHEN points = 0 THEN 'Low' WHEN points <= 1 THEN 'Medium' ELSE 'High' END AS risk_band,
       COUNT(*) AS moves,
       ROUND(100.0 * AVG((driver_showed = 0)::int), 1) AS no_show_pct,
       ROUND(100.0 * AVG((checkin_12h = 0)::int), 1) AS missed_12h_pct
FROM scored
GROUP BY 1
ORDER BY MIN(points);

-- name: backup_time_by_slot
-- Where backups are hard to find: median and slow-end backup time by slot start, weekday vs weekend.
SELECT slot_hour,
       COUNT(*) AS moves,
       ROUND(100.0 * AVG((driver_showed = 0)::int), 1) AS no_show_pct,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY backup_mins) AS median_backup_min,
       PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY backup_mins) AS p90_backup_min,
       ROUND(100.0 * AVG((backup_mins > 150)::int), 1) AS backup_too_slow_at_t2h_pct
FROM bookings
GROUP BY slot_hour
ORDER BY slot_hour;
