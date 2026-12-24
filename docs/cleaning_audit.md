# M1 · Data cleaning audit, v1.1

Run `.\.venv\Scripts\python.exe src/profile_data.py` from the repository with Python 3.14 and the packages in requirements.txt. Keep the extracted folder beside the repository as `zippto_data_v1.1`. The script prints summaries and cost rules only. All nine local inputs matched the ZIP byte for byte after initial profiling.

## Result and reproduction

**316,981 delivered orders and 10,005 linked refunds** across 16 weeks. The raw inputs are unchanged. Run [02_data_cleaning.ipynb](../notebooks/02_data_cleaning.ipynb) from top to bottom in the project environment. It reads the original data independently of the profiling script. It checks the rules before exporting private files to `data/processed/`. Existing outputs must match before a rerun can finish.

## Row reconciliation

Read down the table. Each exclusion applies only to the rows still present. City and clock corrections change values without deleting events.

| Stage | Delivered | Cancelled | Refunded | Total remaining |
|---|---:|---:|---:|---:|
| Raw events | 321,328 | 8,793 | 10,128 | 340,249 |
| Remove 3,702 verified copies | 317,851 | 8,691 | 10,005 | 336,547 |
| Exclude 900 remaining tests | 316,981 | 8,661 | 10,005 | 335,647 |
| Exclude 8,661 cancellations | 316,981 | 0 | 10,005 | 326,986 |
| Save 10,005 refunds separately | 316,981 | 0 | 0 | 316,981 |

**Independent check:** 316,981 + 10,005 + 8,661 + 900 + 3,702 = 340,249. The same five groups reconcile to the raw signed GMV in integer paise. The raw sum includes cancelled orders, copies and tests, so it is not a sales metric.

## What changed and why

| Issue | Before | Rule and verified outcome |
|---|---|---|
| Mixed timestamps | 102,224 legacy_pos rows marked Z and 238,025 unmarked app rows | Interpret app as IST and convert UTC to Asia/Kolkata. All 1,547 IDs in both systems agree after conversion. No missing local timestamps. Q11 counts UTC rows before exclusions. |
| City spellings | 13 labels, 102,359 differences from the store city | Every label maps consistently to one store city. Standardized to Bengaluru (including BLR, Bangalore and bengaluru), Mumbai (Bombay and mumbai), Gurugram (Gurgaon and gurugram) and Hyderabad (Hyd and hyderabad). No row dropped. |
| Duplicate copies | 1,133 exact raw copies. Within repeated IDs city differed for 1,794 IDs and source/time for 1,547. Counts overlap. | After standardizing city and time and dropping the original clock and source columns from the working copy, retain the first of each full-row match. Q10 counts 3,702 removed copies across all statuses (3,477 delivered, 102 cancelled, 123 refunded). Event IDs are then unique. |
| Test events | 917 flagged raw rows, all without registered customers | 17 already removed as copies. Exclude the remaining 900 (870 delivered and 30 cancelled). No remaining test events or unmatched customers, stores or riders. |
| Missing durations | 18,921 missing, exactly cancellations and refunds | No imputation. All 316,981 deliveries have nonnegative durations and positive promises. |
| Blank promo codes | 280,899 raw blanks, none with a positive discount | Keep blanks. 259,991 remain on deliveries. Delivered discounts fall between zero and GMV, fees are nonnegative and basket values positive. |
| Negative refunds | 10,128 raw refund events | Keep 10,005 unique signed events. Strip -R only in a new original_order_id field. Every refund matches a single delivery, customer, store and rider. No refund predates its purchase or exceeds its GMV. |

## Why some records stay and others are excluded

### Test orders and cancellations

The `is_test` flag identifies simulated activity. Counting it as customer demand would distort sales and order counts. All 917 flagged rows also lacked a registered customer match. The flag determines exclusion. An unmatched customer alone would require investigation.

The organizer's `questions.md` specifies delivered orders for business metrics. A cancelled ₹800 basket records an attempt, but including it would add ₹800 to completed sales without a delivery. We excluded the 8,661 remaining cancellations from both exports because of their status. They remain available in the original file for a cancellation study. This decision makes no assumption about costs incurred before cancellation. Raw audit questions still use the full input where required.

### Did we delete rows with missing values?

**No row was removed because a field was empty.** Only two columns had empty fields in the raw orders file. We kept missing values in Pandas and wrote them as empty CSV fields. When loading into SQL, interpret those fields as NULL. We did not write the word NULL, replace blanks with zero or fill them with an average.

| Field | Raw events | Clean deliveries | Separate refunds |
|---|---:|---:|---:|
| Empty `promo_code` | 280,899 | 259,991 | 10,005 |
| Empty `delivered_minutes` | 18,921 | 0 | 10,005 |

No blank promo code accompanied a positive discount. A customer can buy without using a promotion, so the sale remains valid. In the raw data the 18,921 missing times belong to 8,793 cancellations and 10,128 refund events. A cancellation has no completed delivery, and a refund records a financial adjustment. Use the original delivery's duration to measure service. Filling a blank with zero would make an event look like an instant delivery.

### Why keep refunds processed after the study ended?

The study follows purchases placed through 22 November 2026 IST. For example, a ₹1,000 purchase placed at 11:30 PM on 22 November with a ₹300 refund at 1 AM on 23 November contributes ₹700 to net GMV. Cutting off both files at midnight would overstate sales by ₹300 and lose the link to the day order. This is an illustrative example.

All 36 later refunds link to eligible purchases. Attribute them to the purchase's city, date and day or night group. Retain the processing time for traceability. Only refunds present in the supplied data can be counted.

## Using the outputs

- `orders_clean.csv` has one row per delivery. Use created_at_ist for placement time. The window starts 3 August 2026 and ends just before 23 November IST. Launch is 28 September at midnight. Night includes hours 0 through 3. Hours 4 and 5 have no post-launch deliveries. This alone does not establish opening hours.
- `refunds_clean.csv` keeps the refund timestamp in created_at_ist and purchase time in order_placed_ist. Retain all 36 refunds recorded after the final study day. For purchase-based metrics link original_order_id to the delivery order_id and use the delivery time and city.
- Over all 16 weeks delivered GMV is INR 179,631,206.20 and refunds total INR -3,374,553.45. Add signed refunds once for net GMV. For refund percentages use the positive magnitude. These totals are not post-launch answers.
- Contribution treatment of refunds remains a separate business decision. Preserve all assignments for per-user analysis and all enabled stores for zero-order nights.

## Reference checks

42,000 customers, 28 stores, 240 riders, 42,000 assignments and 24 hourly costs. Each reference key is unique, with no empty fields. Hours cover 0 through 23. All assignments match customers. Free delivery has 21,098 users and control has 20,902. Group size alone does not establish randomization.

## Profiling correction

The first AI-written timestamp check inferred one format from the first row and flagged 238,025 app timestamps. Checking each source separately reduced parse failures to zero. The problem was the check itself. No timestamp needed repair to parse.
