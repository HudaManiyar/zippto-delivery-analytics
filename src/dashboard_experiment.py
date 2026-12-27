"""Generate the fixed eight-week M4 comparison from the M2 DuckDB views."""
from math import sqrt, erfc
import json
import pandas as pd


def export_experiment(db, out):
    # Keep zero-order customers. All individual calculations stay in memory.
    users = db.sql("""
        SELECT c.city, a.experiment_group AS arm, a.customer_id,
               count(p.order_id) AS orders, coalesce(sum(p.gmv),0) AS sales,
               coalesce(sum(p.revenue-p.rider-p.packaging),0) AS money,
               count(*) filter(where p.city <> c.city) AS mismatches
        FROM assignments a
        JOIN read_csv('../zippto_data_v1.1/customers.csv') c USING(customer_id)
        LEFT JOIN priced p ON p.customer_id=a.customer_id AND p.is_night
        GROUP BY ALL
    """).df()
    assert users.customer_id.nunique() == len(users) == 42000
    assert users.mismatches.sum() == 0 and users.orders.sum() == 29343
    users["buyers"] = (users.orders > 0).astype(int)
    users["one"] = 1
    bills = db.sql("SELECT city, sum(fixed_cost) AS bill FROM store_nights GROUP BY city").df().set_index("city").bill

    # Same customer-level ratio test as notebook 05, including AOV.
    effects = {}
    for label, numerator, denominator, scale in [
        ("Orders per user", "orders", "one", 1),
        ("Conversion", "buyers", "one", 100),
        ("Average basket", "sales", "orders", 1),
        ("Contribution per user", "money", "one", 1)
    ]:
        row = {}
        variance = 0
        for arm, group in users.groupby("arm"):
            x, y = scale * group[numerator], group[denominator]
            row[arm] = float(x.sum() / y.sum())
            residual = (x - row[arm] * y) / y.mean()
            variance += residual.var() / len(group)
        gap = row["free_delivery"] - row["control"]
        se = sqrt(variance)
        row.update(gap=gap, low=gap-1.96*se, high=gap+1.96*se, p=erfc(abs(gap/se)/sqrt(2)))
        effects[label] = row

    scenarios = {}
    for city in ["All", *sorted(bills.index)]:
        local = users if city == "All" else users[users.city == city]
        bill = bills.sum() if city == "All" else bills[city]
        row = {"observed": float(local.money.sum() - bill)}
        for arm, group in local.groupby("arm"):
            row[arm] = float(group.money.mean() * len(local) - bill)
            row[arm+"_error"] = float(1.96 * group.money.sem() * len(local))
        scenarios[city] = row
    assert round(scenarios["All"]["observed"], 2) == -631513.43
    assert round(scenarios["All"]["control"], 2) == -368265.53
    payload = dict(effects=effects, scenarios=scenarios)
    (out / "experiment.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf8")
