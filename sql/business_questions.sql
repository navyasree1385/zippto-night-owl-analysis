-- Zippto Night Owl: 12 business questions (SQLite)
-- Tables: raw_orders, orders_clean, experiment, stores, rider_cost. Run via notebooks/02_business_analysis.ipynb.
-- "Delivered" everywhere. refund_amount sits on the parent order. since_launch / is_night are IST based.

-- Q1
SELECT COUNT(*) AS delivered_orders FROM orders_clean WHERE status='DELIVERED';

-- Q2
SELECT city, ROUND(SUM(gmv)-SUM(refund_amount),2) AS net_gmv FROM orders_clean
WHERE status='DELIVERED' AND since_launch=1 GROUP BY city ORDER BY net_gmv DESC;

-- Q3
SELECT 100.0*AVG(is_night) AS night_share_pct FROM orders_clean WHERE status='DELIVERED' AND since_launch=1;

-- Q4
SELECT is_night, AVG(gmv) AS aov FROM orders_clean WHERE status='DELIVERED' AND since_launch=1 GROUP BY is_night ORDER BY is_night;

-- Q5
SELECT is_night, 100.0*AVG(delivered_minutes<=promised_minutes) AS on_time_pct FROM orders_clean
WHERE status='DELIVERED' AND since_launch=1 GROUP BY is_night ORDER BY is_night;

-- Q6
WITH d AS (SELECT * FROM orders_clean WHERE status='DELIVERED' AND since_launch=1),
pre AS (SELECT is_night, COUNT(*) n, SUM(0.22*(gmv-discount)+delivery_fee-rc.cost-7) s
        FROM d JOIN rider_cost rc ON rc.hour=d.hour GROUP BY is_night),
fixed AS (SELECT COUNT(*)*56*2300.0 AS cost FROM stores WHERE night_enabled=1)
SELECT is_night, (s - CASE WHEN is_night=1 THEN cost ELSE 0 END)/n AS cm_per_order FROM pre, fixed ORDER BY is_night;

-- Q7
WITH pre AS (SELECT city, COUNT(*) n, SUM(0.22*(gmv-discount)+delivery_fee-rc.cost-7) s
             FROM orders_clean d JOIN rider_cost rc ON rc.hour=d.hour
             WHERE status='DELIVERED' AND since_launch=1 AND is_night=1 GROUP BY city),
fixed AS (SELECT city, COUNT(*)*56*2300.0 AS cost FROM stores WHERE night_enabled=1 GROUP BY city)
SELECT pre.city, (s-cost)/n AS night_cm_per_order FROM pre JOIN fixed USING(city) ORDER BY night_cm_per_order;

-- Q8
WITH c AS (SELECT customer_id, COUNT(*) n FROM orders_clean
           WHERE status='DELIVERED' AND since_launch=1 AND is_night=1 GROUP BY customer_id)
SELECT 100.0*AVG(n>=2) AS repeat_rate_pct, SUM(n>=2) AS repeaters, COUNT(*) AS night_customers FROM c;

-- Q9
SELECT is_night, 100.0*SUM(refund_amount)/SUM(gmv) AS refund_rate_pct FROM orders_clean
WHERE status='DELIVERED' AND since_launch=1 GROUP BY is_night ORDER BY is_night;

-- Q10  (no order_id has conflicting copies once city and time are normalised: see notebook 01)
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates_removed FROM raw_orders;

-- Q11
SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';

-- Q12  (denominator: every assigned user, including those with no orders)
WITH n AS (SELECT customer_id, COUNT(*) k FROM orders_clean
           WHERE status='DELIVERED' AND since_launch=1 AND is_night=1 GROUP BY customer_id),
g AS (SELECT experiment_group, COUNT(*) users, SUM(COALESCE(k,0)) night_orders, 1.0*SUM(COALESCE(k,0))/COUNT(*) per_user
      FROM experiment LEFT JOIN n USING(customer_id) GROUP BY experiment_group)
SELECT *, 100.0*(per_user/(SELECT per_user FROM g WHERE experiment_group='control')-1) AS lift_pct FROM g ORDER BY experiment_group;
