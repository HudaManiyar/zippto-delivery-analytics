-- Run unit_economics.sql first in the same DuckDB session.
-- Q1. Clean deliveries over 16 weeks
SELECT COUNT(*) AS delivered_orders FROM deliveries;

-- Q2. Net GMV by city since launch
SELECT o.city, SUM(o.gmv + COALESCE(CAST(r.gmv AS DECIMAL(14,2)), 0)) AS net_gmv_inr
FROM launched o
LEFT JOIN refunds r ON o.order_id = r.original_order_id
GROUP BY o.city ORDER BY net_gmv_inr DESC;

-- Q3. Night share since launch
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE is_night) / COUNT(*), 4) AS night_pct
FROM launched;

-- Q4. Average basket value since launch
SELECT period, ROUND(AVG(gmv), 2) AS aov_inr
FROM launched GROUP BY period ORDER BY period;

-- Q5. On-time delivery since launch
SELECT period, ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes
                                  THEN 1 ELSE 0 END), 4) AS on_time_pct
FROM launched GROUP BY period ORDER BY period;

-- Q6. Contribution per order since launch
SELECT period, ROUND(SUM(contribution) / SUM(orders), 2) AS margin_inr
FROM economics GROUP BY period ORDER BY period;

-- Q7. Lowest contribution per night order
SELECT city, ROUND(contribution / orders, 2) AS margin_inr
FROM economics WHERE period = 'Night' AND orders > 0
ORDER BY contribution / orders LIMIT 1;

-- Q8. Night repeat rate since launch
WITH buyers AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM launched WHERE is_night GROUP BY customer_id
)
SELECT COUNT(*) AS night_buyers, COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_buyers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE night_orders >= 2) / COUNT(*), 4) AS repeat_pct
FROM buyers;

-- Q9. Refunded GMV as a percentage of GMV
SELECT o.period,
       ROUND(-100.0 * SUM(COALESCE(CAST(r.gmv AS DECIMAL(14,2)), 0)) / SUM(o.gmv), 4) AS refund_pct
FROM launched o LEFT JOIN refunds r ON o.order_id = r.original_order_id
GROUP BY o.period ORDER BY o.period;

-- Q10. Copies removed across the raw file
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS copies_removed FROM raw_events;

-- Q11. Raw timestamps marked UTC
SELECT COUNT(*) AS utc_rows FROM raw_events WHERE ends_with(created_at, 'Z');

-- Q12. Night orders per assigned customer and lift
WITH purchases AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM launched WHERE is_night GROUP BY customer_id
), means AS (
    SELECT a.experiment_group, AVG(COALESCE(p.night_orders, 0)) AS per_user
    FROM assignments a LEFT JOIN purchases p ON a.customer_id = p.customer_id
    GROUP BY a.experiment_group
), comparison AS (
    SELECT MAX(per_user) FILTER (WHERE experiment_group = 'control') AS control,
           MAX(per_user) FILTER (WHERE experiment_group = 'free_delivery') AS free_delivery
    FROM means
)
SELECT ROUND(control, 6) AS control, ROUND(free_delivery, 6) AS free_delivery,
       ROUND(100 * (free_delivery / control - 1), 4) AS lift_pct
FROM comparison;
