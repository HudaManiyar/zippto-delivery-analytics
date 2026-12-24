# M2 | Does Night Owl cover its costs?

**Night delivery lost ₹631,513.43 in contribution across 29,343 orders** from 28 September to 22 November 2026. Each night order left ₹48.71 after the rider and packaging. Allocating all scheduled overnight costs adds ₹70.23 per order, giving −₹21.52. The difference uses full precision before rounding.

| Measure | Day | Night |
|---|---:|---:|
| Deliveries | 144,383 | 29,343 |
| Net revenue | ₹20,067,264.76 | ₹3,336,581.57 |
| Rider expense | ₹5,026,270 | ₹1,701,894 |
| Packaging | ₹1,010,681 | ₹205,401 |
| Night-store expense | ₹0 | ₹2,060,800 |
| Contribution | ₹14,030,313.76 | −₹631,513.43 |
| Contribution per delivery | ₹97.17 | −₹21.52 |

### Contribution per delivery by city and placement hour (IST, INR)

| City | 00–04 | 04–06 | 06–22 | 22–24 | Night deliveries |
|---|---:|---:|---:|---:|---:|
| Bengaluru | −1.77 | — | 97.91 | 88.85 | 10,070 |
| Gurugram | −50.65 | — | 98.46 | 90.26 | 5,239 |
| Hyderabad | −52.14 | — | 97.78 | 91.37 | 5,061 |
| Mumbai | −9.41 | — | 97.91 | 90.41 | 8,973 |

All bands exclude the ending hour. No deliveries occurred from 04:00 to 06:00. Each city had ₹515,200 in night-store bills. Hyderabad spread this over roughly half as many deliveries as Bengaluru. Hyderabad has the largest loss per order. Gurugram has the largest total night loss at ₹265,379.95.

### Calculation and joins

1. Filter the cleaned deliveries to the launch period. Use IST placement time. LEFT JOIN one rider rate per hour and CROSS JOIN the single cost rule. Revenue = 22% × (GMV − discount) + customer fee. Subtract the hourly rider rate and ₹7 packaging. The cost sheet does not specify a refund deduction in this formula. Signed refunds enter Q2 and Q9 separately.
2. CROSS JOIN 16 enabled stores with 56 dates. LEFT JOIN night order counts on store ID and date. All 896 scheduled store-nights had deliveries. A separate in-memory test removed all demand from one store-night and verified that its ₹2,300 charge and the full ₹2,060,800 remained.
3. Each occupied store-night’s ₹2,300 is shared across that store’s orders. For these city and band totals, sum each bill once via UNION ALL. This gives the same result without rounding individual shares. Keep empty nights in their own city. Divide by all delivered orders in each group. These averages include fixed costs and cannot predict the gain from one more delivery while a store is open.
4. M3 adds two LEFT JOINs. Match deliveries to refunds by original order ID for Q2 and Q9. For Q12 start with assignments and attach per-customer night counts, including zero for non-buyers. Check key uniqueness before using totals.

Run [the notebook](../notebooks/03_unit_economics.ipynb) in the project environment after M1. The [SQL file](../sql/unit_economics.sql) runs from the repository root in a fresh DuckDB session. The model covers the supplied costs only. The observed change in frequency needs the M4 experiment review before recommending a fee policy.
