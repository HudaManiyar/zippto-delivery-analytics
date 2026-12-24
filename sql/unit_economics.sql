-- Run in DuckDB from the repository root after the cleaning notebook.
CREATE OR REPLACE TABLE deliveries AS SELECT * FROM read_csv('data/processed/orders_clean.csv', types={'created_at_ist':'VARCHAR'});
CREATE OR REPLACE TABLE refunds AS SELECT * FROM read_csv('data/processed/refunds_clean.csv');
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv('../zippto_data_v1.1/stores.csv');
CREATE OR REPLACE TABLE rates AS SELECT * FROM read_csv('../zippto_data_v1.1/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE rules AS SELECT * FROM read_json_auto('../zippto_data_v1.1/cost_sheet.json');
CREATE OR REPLACE TABLE assignments AS SELECT * FROM read_csv('../zippto_data_v1.1/experiment_assignment.csv');
CREATE OR REPLACE TABLE raw_events AS SELECT * FROM read_csv('../zippto_data_v1.1/orders.csv', all_varchar=true);

-- 1. Which orders belong to Night Owl?
CREATE OR REPLACE VIEW launched AS
SELECT order_id, customer_id, store_id, city,
       CAST(left(created_at_ist, 10) AS DATE) AS order_date,
       hour_ist, is_night, promised_minutes, delivered_minutes,
       CAST(gmv AS DECIMAL(14,2)) AS gmv,
       CAST(discount AS DECIMAL(14,2)) AS discount,
       CAST(delivery_fee AS DECIMAL(14,2)) AS fee,
       CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
       CASE WHEN hour_ist < 4 THEN '00-04'
            WHEN hour_ist < 6 THEN '04-06'
            WHEN hour_ist < 22 THEN '06-22'
            ELSE '22-24' END AS band
FROM deliveries
WHERE since_launch;
SELECT period, COUNT(*) AS orders, MIN(order_date) AS first_day, MAX(order_date) AS last_day
FROM launched GROUP BY period ORDER BY period;

-- 2. What does Zippto keep from a basket?
CREATE OR REPLACE VIEW priced AS
SELECT o.*,
       CAST(c.gross_margin_on_goods AS DECIMAL(6,4)) * (o.gmv - o.discount) + o.fee AS revenue,
       CAST(r.rider_cost_per_order AS DECIMAL(10,2)) AS rider,
       CAST(c.packaging_cost_per_order AS DECIMAL(10,2)) AS packaging
FROM launched o
LEFT JOIN rates r ON o.hour_ist = r.hour
CROSS JOIN rules c;
SELECT period, COUNT(*) AS orders, ROUND(AVG(gmv),2) AS basket,
       ROUND(AVG(discount),2) AS discount_inr, ROUND(AVG(fee),2) AS fee_inr,
       ROUND(AVG(revenue),2) AS revenue_inr, ROUND(AVG(rider),2) AS rider_inr,
       ROUND(AVG(revenue - rider - packaging),2) AS left_before_store
FROM priced GROUP BY period ORDER BY period;

-- 3. Which stores opened even when no one ordered?
CREATE OR REPLACE VIEW store_nights AS
WITH demand AS (
    SELECT store_id, order_date, COUNT(*) AS orders
    FROM launched WHERE is_night GROUP BY store_id, order_date
)
SELECT s.store_id, s.city, CAST(d.day AS DATE) AS order_date,
       COALESCE(n.orders, 0) AS orders,
       CAST(c.night_store_cost_per_store_per_night_inr AS DECIMAL(12,2)) AS fixed_cost
FROM stores s
CROSS JOIN generate_series(DATE '2026-09-28', DATE '2026-11-22', INTERVAL 1 DAY) d(day)
CROSS JOIN rules c
LEFT JOIN demand n ON s.store_id = n.store_id AND d.day = n.order_date
WHERE s.night_enabled;
SELECT city, COUNT(*) AS store_nights, SUM(orders) AS deliveries,
       COUNT(*) FILTER (WHERE orders = 0) AS empty_nights,
       SUM(CASE WHEN orders = 0 THEN fixed_cost ELSE 0 END) AS empty_cost,
       SUM(fixed_cost) AS all_store_cost
FROM store_nights GROUP BY city ORDER BY city;

-- 4. How much is left after the store bill?
CREATE OR REPLACE VIEW economics AS
WITH entries AS (
    SELECT city, period, band, COUNT(*) AS orders, SUM(gmv) AS gmv,
           SUM(discount) AS discounts, SUM(fee) AS fees, SUM(revenue) AS revenue,
           SUM(rider) AS rider, SUM(packaging) AS packaging, 0 AS store_cost
    FROM priced GROUP BY city, period, band
    UNION ALL
    SELECT city, 'Night', '00-04', 0, 0, 0, 0, 0, 0, 0, SUM(fixed_cost)
    FROM store_nights GROUP BY city
)
SELECT city, period, band, SUM(orders) AS orders, SUM(gmv) AS gmv,
       SUM(discounts) AS discounts, SUM(fees) AS fees, SUM(revenue) AS revenue,
       SUM(rider) AS rider, SUM(packaging) AS packaging, SUM(store_cost) AS store_cost,
       SUM(revenue - rider - packaging - store_cost) AS contribution
FROM entries GROUP BY city, period, band;
SELECT period, SUM(orders) AS orders, ROUND(SUM(revenue),2) AS revenue,
       SUM(rider) AS rider, SUM(packaging) AS packaging, SUM(store_cost) AS store_cost,
       ROUND(SUM(contribution),2) AS contribution,
       ROUND(SUM(contribution) / SUM(orders),2) AS inr_per_order
FROM economics GROUP BY period ORDER BY period;

-- 5. Which city and hour band drive the result?

WITH bands AS (SELECT unnest(['00-04','04-06','06-22','22-24']) AS band),
cities AS (SELECT DISTINCT city FROM stores)
SELECT c.city, b.band, COALESCE(e.orders,0) AS orders,
       e.gmv, e.discounts, e.fees, ROUND(e.revenue,2) AS revenue,
       e.rider, e.packaging, e.store_cost, ROUND(e.contribution,2) AS contribution,
       ROUND(e.contribution / NULLIF(e.orders,0),2) AS inr_per_order
FROM cities c CROSS JOIN bands b
LEFT JOIN economics e ON c.city = e.city AND b.band = e.band
ORDER BY c.city, b.band;

-- 6. Compare day and night within each city

SELECT city, period, SUM(orders) AS orders,
       ROUND(SUM(contribution),2) AS contribution,
       ROUND(SUM(contribution) / NULLIF(SUM(orders),0),2) AS inr_per_order
FROM economics GROUP BY city, period ORDER BY city, period;
