-- Dialect: DuckDB / PostgreSQL (reference definitions matching Python cleaning & M3 logic)
-- Assumes cleaned tables/views loaded from data/cleaned/ (orders_clean, orders_delivered_clean, orders_refunds, exp_clean)

-- Q1: Delivered orders (all 16 weeks)
SELECT COUNT(DISTINCT order_id) AS delivered_orders_16w
FROM orders_delivered_clean;

-- Q2: Net GMV by city since launch, ranked
WITH d AS (
  SELECT city_clean, SUM(gmv) AS gross_gmv
  FROM orders_delivered_clean
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30'
  GROUP BY city_clean
),
r AS (
  SELECT city_clean, SUM(ABS(gmv)) AS refund_gmv
  FROM orders_refunds
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30'
  GROUP BY city_clean
)
SELECT d.city_clean,
       d.gross_gmv - COALESCE(r.refund_gmv, 0) AS net_gmv,
       RANK() OVER (ORDER BY d.gross_gmv - COALESCE(r.refund_gmv, 0) DESC) AS gmv_rank
FROM d LEFT JOIN r USING (city_clean);

-- Q3: Night share (%) since launch
SELECT 100.0 * AVG(CASE WHEN is_night THEN 1.0 ELSE 0.0 END) AS night_share_pct
FROM orders_delivered_clean
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30';

-- Q4 & Q5: AOV and On-time % by night/day since launch
SELECT is_night,
       AVG(gmv) AS aov,
       100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM orders_delivered_clean
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30'
GROUP BY is_night;

-- Q6 & Q7: Contribution margin (computed in Python with hourly rider lookup + zero-order night store-nights)
-- See notebooks/data_exploration.ipynb and data/cleaned/m2_unit_economics.csv

-- Q8: Night repeat rate (>= 2 orders)
WITH cust_night AS (
  SELECT customer_id, COUNT(DISTINCT order_id) AS night_orders
  FROM orders_delivered_clean
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30' AND is_night
  GROUP BY customer_id
)
SELECT 100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0.0 END) AS night_repeat_rate_pct
FROM cust_night;

-- Q9: Refund rate (% of GMV) by night/day since launch
WITH d AS (
  SELECT is_night, SUM(gmv) AS gross_gmv
  FROM orders_delivered_clean
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30'
  GROUP BY is_night
),
r AS (
  SELECT is_night, SUM(ABS(gmv)) AS refund_gmv
  FROM orders_refunds
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30'
  GROUP BY is_night
)
SELECT d.is_night, 100.0 * COALESCE(r.refund_gmv, 0) / NULLIF(d.gross_gmv, 0) AS refund_rate_pct
FROM d LEFT JOIN r USING (is_night);

-- Q10: Exact duplicate rows removed (1133 in Python audit: 340249 -> 339116)
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_ids_in_raw
FROM orders_raw;

-- Q11: Raw rows with UTC timestamps (101790 in Python audit)
SELECT COUNT(*) AS utc_rows
FROM orders_raw
WHERE created_at LIKE '%Z' OR created_at LIKE '%+00:00';

-- Q12: Night orders per assigned user by experiment_group + % lift
WITH users AS (
  SELECT experiment_group, COUNT(DISTINCT customer_id) AS assigned_users
  FROM exp_clean
  GROUP BY experiment_group
),
night_ord AS (
  SELECT e.experiment_group, COUNT(DISTINCT d.order_id) AS night_orders
  FROM orders_delivered_clean d
  JOIN exp_clean e USING (customer_id)
  WHERE d.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00+05:30' AND d.is_night
  GROUP BY e.experiment_group
)
SELECT u.experiment_group,
       COALESCE(n.night_orders, 0) * 1.0 / u.assigned_users AS night_orders_per_user
FROM users u LEFT JOIN night_ord n USING (experiment_group);