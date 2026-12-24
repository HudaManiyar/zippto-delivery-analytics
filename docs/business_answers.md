# M3 | Business answers

All amounts are INR. The launch window runs from 28 September through 22 November 2026 IST. Night covers midnight up to 04:00. Q1 covers all 16 weeks and Q10–11 use the original events. These values were checked independently with Pandas.

Run [the worked notebook](../notebooks/04_business_questions.ipynb) or run [setup and economics](../sql/unit_economics.sql) followed by [the queries](../sql/business_questions.sql) in a fresh DuckDB session from the repository root. See [cost rules](unit_economics.md) and [cleaning audit](cleaning_audit.md) for definitions.

| Question | Answer | Producing SQL |
|---|---|---|
| Q1. Clean deliveries over 16 weeks | 316,981 | `SELECT COUNT(*) AS delivered_orders FROM deliveries;` |
| Q2. Net GMV by city since launch | 1. Bengaluru ₹32,123,771.74<br>2. Mumbai ₹29,164,027.49<br>3. Gurugram ₹17,017,372.66<br>4. Hyderabad ₹16,815,852.52 | `SELECT o.city, SUM(o.gmv + COALESCE(CAST(r.gmv AS DECIMAL(14,2)), 0)) AS net_gmv_inr FROM launched o LEFT JOIN refunds r ON o.order_id = r.original_order_id GROUP BY o.city ORDER BY net_gmv_inr DESC;` |
| Q3. Night share since launch | 16.8904% | `SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE is_night) / COUNT(*), 4) AS night_pct FROM launched;` |
| Q4. Average basket value since launch | Night ₹475.08 · Day ₹575.30 | `SELECT period, ROUND(AVG(gmv), 2) AS aov_inr FROM launched GROUP BY period ORDER BY period;` |
| Q5. On-time delivery since launch | Night 80.3122% · Day 66.5840% | `SELECT period, ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END), 4) AS on_time_pct FROM launched GROUP BY period ORDER BY period;` |
| Q6. Contribution per order since launch | Night −₹21.52 · Day +₹97.17 | `SELECT period, ROUND(SUM(contribution) / SUM(orders), 2) AS margin_inr FROM economics GROUP BY period ORDER BY period;` |
| Q7. Lowest contribution per night order | Hyderabad −₹52.14 | `SELECT city, ROUND(contribution / orders, 2) AS margin_inr FROM economics WHERE period = 'Night' AND orders > 0 ORDER BY contribution / orders LIMIT 1;` |
| Q8. Night repeat rate since launch | 7,687 of 8,968 buyers · 85.7159% | `WITH buyers AS ( SELECT customer_id, COUNT(*) AS night_orders FROM launched WHERE is_night GROUP BY customer_id ) SELECT COUNT(*) AS night_buyers, COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_buyers, ROUND(100.0 * COUNT(*) FILTER (WHERE night_orders >= 2) / COUNT(*), 4) AS repeat_pct FROM buyers;` |
| Q9. Refunded GMV as a percentage of GMV | Night 2.7188% · Day 1.8104% | `SELECT o.period, ROUND(-100.0 * SUM(COALESCE(CAST(r.gmv AS DECIMAL(14,2)), 0)) / SUM(o.gmv), 4) AS refund_pct FROM launched o LEFT JOIN refunds r ON o.order_id = r.original_order_id GROUP BY o.period ORDER BY o.period;` |
| Q10. Copies removed across the raw file | 3,702 | `SELECT COUNT(*) - COUNT(DISTINCT order_id) AS copies_removed FROM raw_events;` |
| Q11. Raw timestamps marked UTC | 102,224 | `SELECT COUNT(*) AS utc_rows FROM raw_events WHERE ends_with(created_at, 'Z');` |
| Q12. Night orders per assigned customer and lift | Free delivery 0.746706 · Control 0.650129 · Lift +14.8550% | `WITH purchases AS ( SELECT customer_id, COUNT(*) AS night_orders FROM launched WHERE is_night GROUP BY customer_id ), means AS ( SELECT a.experiment_group, AVG(COALESCE(p.night_orders, 0)) AS per_user FROM assignments a LEFT JOIN purchases p ON a.customer_id = p.customer_id GROUP BY a.experiment_group ), comparison AS ( SELECT MAX(per_user) FILTER (WHERE experiment_group = 'control') AS control, MAX(per_user) FILTER (WHERE experiment_group = 'free_delivery') AS free_delivery FROM means ) SELECT ROUND(control, 6) AS control, ROUND(free_delivery, 6) AS free_delivery, ROUND(100 * (free_delivery / control - 1), 4) AS lift_pct FROM comparison;` |

## Reading the answers

- **Q1** — Count every cleaned delivery before applying the launch filter.
- **Q2** — LEFT JOIN keeps purchases with no refund. COALESCE turns a missing adjustment into zero. Refunds already have a negative sign. The purchase determines the city and date.
- **Q3** — Count night orders and divide by all delivered orders since launch.
- **Q4** — Use gross basket value before discounts and fees.
- **Q5** — Compare each duration with its own promise. Exactly on the promised minute counts.
- **Q6** — Use the M2 totals including all overnight bills. Only round the final quotient.
- **Q7** — Rank using the unrounded loss per order. Total loss would answer a different question.
- **Q8** — First count night orders per buyer. The denominator is customers with at least one night order.
- **Q9** — Use the magnitude of the total refund divided by gross sales. Link by purchase, including the 36 late refunds.
- **Q10** — M1 verified that normalized rows agree within each event ID. Refund IDs still include -R. Count excess occurrences before excluding tests, including 17 test copies.
- **Q11** — Count the original Z markers before converting clocks or excluding any rows.
- **Q12** — Start with all assignments. LEFT JOIN each customer’s order count and use zero for non-buyers. Compare the unrounded group averages. This is a descriptive result. M4 will assess uncertainty and business impact.
