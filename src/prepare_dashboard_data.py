"""Run from repository root after cleaning. Only aggregate rows leave DuckDB."""
from pathlib import Path
from itertools import product
import duckdb
import pandas as pd

root = Path(__file__).resolve().parents[1]
if Path.cwd() != root:
    raise SystemExit("Run from the repository root")
db = duckdb.connect()
db.execute((root / "sql/unit_economics.sql").read_text(encoding="utf8")).fetchall()
assert db.sql("select count(*) from store_nights where orders > 0").fetchall() == [(896,)]
# Share each fixed bill once across the full store-night, before filtering.
db.execute("""
CREATE TEMP TABLE facts AS
SELECT p.*,
       'W' || (1 + (p.order_date - DATE '2026-09-28') // 7) AS wk,
       a.experiment_group AS arm,
       'Store ' || dense_rank() over (partition by p.city order by p.store_id) AS location,
       -coalesce(r.gmv,0) AS refund,
       CASE WHEN p.is_night THEN n.fixed_cost/n.orders ELSE 0 END AS fixed,
       revenue - rider - packaging - fixed AS contribution
FROM priced p
JOIN assignments a USING(customer_id)
LEFT JOIN refunds r ON p.order_id = r.original_order_id
LEFT JOIN store_nights n ON n.store_id=p.store_id AND n.order_date=p.order_date
""")
assert db.sql("select count(*),count(distinct order_id),round(sum(fixed)) from facts").fetchall()==[(173726,173726,2060800)]
# Count repeat buyers inside every selectable subset instead of adding distinct counts.
tables = []
for city, week, arm, band in product(["'All'", "city", "city, location"], ["'All'", "wk"], ["'All'", "arm"], ["'All'", "period", "band"]):
    place = "city AS market, location" if city == "city, location" else f"{city} AS market, 'All' AS location"
    # The night band is already covered by period = Night.
    where = "WHERE NOT is_night" if band == "band" else ""
    tables.append(db.sql(f"""
    WITH buyers AS (
        SELECT {place}, {week} AS window_name, {arm} AS cohort, {band} AS segment,
               customer_id, count(*) AS orders, sum(gmv) AS sales, sum(refund) AS refunded,
               sum(discount) AS discounts, sum(fee) AS fees, sum(revenue) AS revenue,
               sum(rider) AS rider, sum(packaging) AS packaging, sum(fixed) AS fixed,
               sum(contribution) AS contribution, sum(delivered_minutes) AS minutes,
               count(*) filter(where delivered_minutes <= promised_minutes) AS timely
        FROM facts {where} GROUP BY ALL
    )
    SELECT market, location, window_name, cohort, segment,
           count(*) AS buyers, count(*) filter(where orders>=2) AS repeats,
           sum(orders) AS orders, sum(sales) AS sales, sum(refunded) AS refunded,
           sum(discounts) AS discounts, sum(fees) AS fees, sum(revenue) AS revenue,
           sum(rider) AS rider, sum(packaging) AS packaging, sum(fixed) AS fixed,
           sum(contribution) AS contribution, sum(minutes) AS minutes, sum(timely) AS timely
    FROM buyers GROUP BY ALL
    """).df())
summary = pd.concat(tables, ignore_index=True)
assert not summary.duplicated(list(summary.columns[:5])).any()
base = summary.query("market == 'All' and window_name == 'All' and cohort == 'All'").set_index("segment")
assert base.loc["Night","repeats"] == 7687 and base.loc["Night","buyers"] == 8968
assert round(base.loc["Night","contribution"],2) == -631513.43
assert round(base.loc["Day","contribution"],2) == 14030313.76
assert round(base.loc["All","sales"]-base.loc["All","refunded"],2) == 95121024.41
hourly = db.sql("""SELECT city, wk, arm, hour_ist, count(*) AS orders FROM facts GROUP BY ALL""").df()
sizes = db.sql("SELECT experiment_group AS arm, count(*) AS users FROM assignments GROUP BY ALL").df()
out = root / "dashboard" / "aggregates"
out.mkdir(parents=True, exist_ok=True)
for name,frame in [("summary",summary), ("hourly",hourly), ("sizes",sizes)]:
    print(name,len(frame))
    db.register("export_table",frame)
    db.execute(f"COPY export_table TO 'dashboard/aggregates/{name}.parquet' (FORMAT parquet)")
    db.unregister("export_table")



from dashboard_experiment import export_experiment
export_experiment(db, out)
