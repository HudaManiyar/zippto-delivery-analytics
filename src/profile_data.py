"""Read-only exploration of Zippto v1.1. Prints summaries only."""
import json
from pathlib import Path
import pandas as pd

repo = Path(__file__).resolve().parents[1]
data = repo.parent / "zippto_data_v1.1"

# 1. Check each file before joining anything.
tables = {}
for name, key in [
    ("orders", "order_id"),
    ("customers", "customer_id"),
    ("stores", "store_id"),
    ("riders", "rider_id"),
    ("experiment_assignment", "customer_id"),
    ("cost_rider_by_hour", "hour"),
]:
    df = pd.read_csv(data / f"{name}.csv", keep_default_na=False, na_values=[""])
    tables[name] = df
    print(name, df.shape, "extra exact rows", df.duplicated().sum(),
          "repeated keys after first", df[key].duplicated().sum())
    print(pd.DataFrame({"Missing": df.isna().sum(), "Distinct": df.nunique()}))

# 2. Inspect labels without changing them.
orders = tables["orders"]
print(orders.dtypes)
for column in ["status", "source_system", "city", "is_test"]:
    print(orders[column].value_counts(dropna=False))
print("Store cities", tables["stores"]["city"].unique())
print(pd.crosstab(orders["status"], orders["gmv"] < 0))

# 3. Check whether the raw timestamps can be read. No timezone conversion.
print(pd.crosstab(orders["source_system"], orders["created_at"].str.endswith("Z")))
for source, rows in orders.groupby("source_system"):
    times = pd.to_datetime(rows["created_at"], errors="coerce")
    print(source, "unreadable", times.isna().sum(), times.min(), times.max())

# 4. Compare events and keys. A refund may have its own ID.
print(pd.crosstab(orders["status"], orders["delivered_minutes"].isna()))
print(pd.crosstab(orders["status"], orders.duplicated()))
delivered = orders[orders["status"] == "DELIVERED"]
refunds = orders[orders["status"] == "REFUNDED"]
print("Refund IDs matching deliveries", refunds["order_id"].isin(delivered["order_id"]).sum())
print("Refund ID lengths", refunds["order_id"].str.len().value_counts())
print("Delivery ID lengths", delivered["order_id"].str.len().value_counts())
print("Repeated delivery IDs", delivered["order_id"].duplicated().sum())
print("Repeated refund IDs", refunds["order_id"].duplicated().sum())
for name, key in [("customers", "customer_id"), ("stores", "store_id"), ("riders", "rider_id")]:
    print(name, "unmatched order rows", (~orders[key].isin(tables[name][key])).sum())

store_cities = tables["stores"].set_index("store_id")["city"]
expected = orders["store_id"].map(store_cities)
print("City label differences", (orders["city"] != expected).sum())
print(pd.crosstab(orders["city"], expected))
assignments = tables["experiment_assignment"]
print("Unknown assigned customers", (~assignments["customer_id"].isin(tables["customers"]["customer_id"])).sum())
print(assignments["experiment_group"].value_counts())
print("All hours covered", set(tables["cost_rider_by_hour"]["hour"]) == set(range(24)))

# 5. Test the refund suffix as a hypothesis, keeping original IDs intact.
base_ids = refunds["order_id"].str.removesuffix("-R")
print("Refunds ending in -R", refunds["order_id"].str.endswith("-R").sum())
print("Matching base IDs", base_ids.isin(delivered["order_id"]).sum())
delivery_pairs = pd.MultiIndex.from_arrays([delivered["order_id"], delivered["customer_id"]])
refund_pairs = pd.MultiIndex.from_arrays([base_ids, refunds["customer_id"]])
print("Matching base ID and customer", refund_pairs.isin(delivery_pairs).sum())
print("Unmatched customers by test flag")
print(pd.crosstab(orders["is_test"], orders["customer_id"].isin(tables["customers"]["customer_id"])))

# Which fields disagree within a repeated ID?
repeated = orders[orders["order_id"].duplicated(keep=False)]
distinct = repeated.groupby("order_id").nunique(dropna=False)
print("IDs with differences by field", (distinct > 1).sum().to_dict())
print("Extra rows ignoring city only", orders.duplicated(subset=orders.columns.drop("city")).sum())
print("Extra rows by test flag", orders.loc[orders["order_id"].duplicated(), "is_test"].value_counts())

# Compare recorded clock readings only. Do not change the raw timestamps.
clocks = pd.to_datetime(repeated["created_at"].str.removesuffix("Z"), format="mixed")
by_id = clocks.groupby(repeated["order_id"])
print("Clock spans within repeated IDs")
print((by_id.max() - by_id.min()).value_counts())
print("Distinct timestamps per ID")
print(repeated.groupby("order_id")["created_at"].nunique().value_counts())
print("IDs with multiple timestamps in one source",
      (repeated.groupby(["order_id", "source_system"])["created_at"].nunique() > 1).sum())

# 6. How many people registered, placed an order or received a delivery?
print("\nCUSTOMERS AND STORES")
customers = tables["customers"]
registered = customers["customer_id"]
dates = pd.to_datetime(customers["signup_date"])
print("Signup dates", dates.nunique(), dates.min().date(), dates.max().date())
print(customers["city"].value_counts())
print(orders.groupby("is_test")["customer_id"].nunique())
has_event = registered.isin(orders["customer_id"])
has_delivery = registered.isin(delivered["customer_id"])
print("No event", (~has_event).sum())
print("Event but no delivery", (has_event & ~has_delivery).sum())
print("No delivery", (~has_delivery).sum())
stores = tables["stores"]
print(pd.crosstab(stores["city"], stores["night_enabled"]))
print(tables["riders"]["city"].value_counts())

# 7. Read the rules separately from the amounts customers paid.
print("\nCOSTS AND FEES")
with open(data / "cost_sheet.json", encoding="utf-8") as file:
    costs = json.load(file)
print(costs)
print(tables["cost_rider_by_hour"].sort_values("hour").to_string(index=False))
enabled = stores["night_enabled"].sum()
print("Night stores", enabled)
print("Cost per night (INR)", enabled * costs["night_store_cost_per_store_per_night_inr"])
for column in ["promo_code", "promised_minutes", "delivered_minutes"]:
    print(orders[column].value_counts(dropna=False))
print(pd.crosstab(orders["promo_code"].isna(), orders["discount"] > 0))
print(pd.crosstab(orders["status"], orders["delivery_fee"]))

# 8. Inspect recorded fees only. Repeated rows remain in these counts.
print("\nEXPERIMENT AND FEES (preliminary, assuming app times are IST)")
print(pd.crosstab(assignments["assigned_at"], assignments["experiment_group"]))
sample = delivered[~delivered["is_test"]]
stamp = sample["created_at"]
utc = stamp.str.endswith("Z")
local = pd.to_datetime(stamp[~utc]).dt.tz_localize("Asia/Kolkata")
converted = pd.to_datetime(stamp[utc], utc=True).dt.tz_convert("Asia/Kolkata")
times = pd.concat([local, converted]).sort_index()
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
hours = times[times >= launch].dt.hour
fees = sample.loc[hours.index, "delivery_fee"]
print(pd.crosstab(hours, fees, rownames=["IST hour"]))
group_lookup = assignments.set_index("customer_id")["experiment_group"]
groups = sample.loc[hours.index, "customer_id"].map(group_lookup)
period = (hours < 4).map({True: "Night", False: "Day"})
print("Missing assignments", groups.isna().sum())
print(pd.crosstab([period, groups], fees, rownames=["Period", "Group"]))

