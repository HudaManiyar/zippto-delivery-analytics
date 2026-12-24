# Zippto Night Owl | What we learned from exploration

**Decision to investigate** — Does demand between midnight and 4 AM IST cover the extra cost of night delivery? Does waiving the fee generate enough additional business to justify it?

The cost pressure is clear. A night order costs ₹24 more in rider expenses than an order between 6 AM and 10 PM. Each enabled store also costs ₹2,300 per night, even with zero orders. **Profitability and the effect of free delivery remain open questions.** The figures below describe the original v1.1 files before cleaning.

## 1. What does one row represent?

| File | Rows | Meaning and connection |
|---|---:|---|
| orders.csv | 340,249 | A recorded event. One purchase can generate a delivery and a separate refund. Repeated records also occur. |
| customers.csv | 42,000 | One registered customer. Match using customer_id. |
| experiment_assignment.csv | 42,000 | One group assignment per customer. Start here to include people who placed no orders. |
| stores.csv | 28 | One store. Use store_id to verify city and night eligibility. |
| riders.csv | 240 | One registered rider. Match using rider_id. This file does not record shifts. |
| cost_rider_by_hour.csv | 24 | One rate per clock hour, charged per order. Look up the local order hour after checking time zones. |
| cost_sheet.json | 1 object | Three financial parameters and a note. Loading the object as one row and four columns preserved all four fields. |

The two remaining files are documentation. README.md describes the inputs and questions.md defines the 12 questions. Launch was 28 September 2026 at midnight IST. We interpret night as 00:00 inclusive to 04:00 exclusive.

## 2. Same store footprint, different customer populations

| City | Registered customers | Stores | Night-enabled | Registered riders |
|---|---:|---:|---:|---:|
| Bengaluru | 14,374 | 7 | 4 | 60 |
| Mumbai | 12,641 | 7 | 4 | 60 |
| Gurugram | 7,527 | 7 | 4 | 60 |
| Hyderabad | 7,458 | 7 | 4 | 60 |
| **Total** | **42,000** | **28** | **16** | **240** |

Each city incurs ₹9,200 per scheduled night. Across all four cities that is ₹36,800. For 56 complete nights this would total ₹20,60,800. Confirm the reporting boundary before using this estimate in the final answers.

**Hypothesis to test:** A city with fewer night orders may have a higher fixed cost per order. For example, one store receiving 100 orders spreads ₹2,300 over them at ₹23 each. With 10 orders the same cost becomes ₹230 each. With zero orders the full ₹2,300 still belongs in the city total. Registration counts alone cannot tell us actual demand or staffing.

## 3. Who pays whom?

| Local time, end excluded | Rider expense per order |
|---|---:|
| 00:00–04:00 | ₹58 |
| 04:00–06:00 | ₹42 |
| 06:00–22:00 | ₹34 |
| 22:00–24:00 | ₹42 |

The **delivery fee** is paid by the customer to Zippto. The **rider expense** is paid by Zippto. The hourly table determines the expense. The order record supplies the fee. Using ₹34 for every day order would miss the ₹42 bands.

- Net revenue = 0.22 × (GMV − discount) + delivery fee.
- Contribution before store costs = net revenue − rider expense − ₹7 packaging.
- For night margin per order, subtract all applicable store-night costs from total contribution before dividing by delivered orders. Include nights with no sales. Confirm refund treatment separately.

## 4. Customers, assignments and the experiment

There were 42,000 customers across **400 distinct signup dates**, from 30 June 2025 to 3 August 2026. Counting dates answers a different question from counting people.

Of 40,403 distinct customer IDs in the raw event file, one is a test ID. Matching the IDs gives 40,402 registered customers with events and 1,598 with none. Another 68 had events but no delivered order. In total, 1,666 registered customers had no recorded delivery across the raw period.

All customers were assigned on 28 September 2026. The preliminary fee check used post-launch, non-test delivered rows including repeats. It treated app timestamps as IST and converted explicitly marked UTC timestamps for comparison.

| Assignment | Users | Observed day fee | Observed night fee |
|---|---:|---:|---:|
| Control, regular pricing | 20,902 | ₹15 | ₹25 |
| Free delivery, night fee waived | 21,098 | ₹15 | ₹0 |

For identical baskets the waiver reduces net revenue by ₹25 per night order. Whether the offer attracts enough extra orders to improve total contribution is unknown. All refund rows also show a zero fee, so counting every ₹0 row would overstate free deliveries.

For Q12, divide night orders by **all assigned users in each group**, including those with zero orders. Otherwise the analysis misses people who never converted. Check baseline balance, conversion, frequency, basket value, contribution, uncertainty and weekly persistence. Similar group sizes alone cannot verify randomization.

## 5. Which apparent data problems need action?

| Observation | What we learned |
|---|---|
| 321,328 delivered, 8,793 cancelled and 10,128 refund rows | These sum to 340,249 raw events. The delivered count still includes duplicates and tests. |
| 336,547 distinct order IDs | 3,702 occurrences beyond the first, but only 1,133 exact copies. Compare normalized timestamps and city labels before deciding which rows to remove. |
| 917 test rows | All use the unmatched customer ID. Seventeen overlap with repeated-ID counts. Subtracting both totals independently would double-count exclusions. |
| 13 city labels for four cities | All store and rider IDs match reference records. Store lookups explain 102,359 spelling differences, including BLR, Bombay, Gurgaon and Hyd. |
| 102,224 UTC-marked legacy rows and 238,025 unmarked app rows | Within 1,547 repeated IDs the clocks differ by exactly 5½ hours. Confirm offset direction before classifying orders. |
| 10,128 negative refund rows | Removing the suffix -R for comparison links every refund to a delivery with the same customer. Verify amounts and uniqueness before combining financial records. |
| 280,899 blank promo codes | None had a positive discount. All 59,350 populated codes had positive discounts. Observed codes were SAVE15 and NIGHT15. |
| 18,921 blank delivery durations | Exactly the cancelled and refunded rows. Every delivered row has a duration. Filling blanks with zero would distort performance. |

The other six data files had no missing fields under the empty-field check. The detailed counts are in the [raw audit](cleaning_audit.md).

## 6. Checks to carry into cleaning and SQL

1. Confirm local time and the end of the reporting window. Some app records extend into 23 November. The preliminary post-launch delivery check showed no orders from 04:00 to 06:00. Determine whether this reflects service hours or data coverage.
2. Reconcile tests, duplicates, deliveries, cancellations and refunds in a documented order. Preserve raw counts for the audit.
3. Compare each delivered duration against its own promise. Promises are 10 or 15 minutes and observed durations range from 4 to 27 minutes.
4. Reconcile store-night costs independently of order volume before deciding which cities are profitable.

**AI review example:** The first timestamp check inferred a single format and flagged 238,025 app timestamps. Parsing each source separately produced zero parse failures. This corrected the check and left the source records intact. A successful parse still does not establish the time zone.

### Evidence

See the [consolidated exploration notebook](../notebooks/01_exploratory_data_analysis.ipynb) for all seven tables and the customer, city and fee comparisons. It expects the private zippto_data_v1.1 folder beside the repository.
