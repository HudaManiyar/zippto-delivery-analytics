# Night Owl, explained with one store

**Should Zippto stay open at night? And if it does, should it offer free delivery?** These are two separate decisions. A store could earn enough to stay open when it charges a delivery fee and lose money when it waives that fee.

The examples below use made-up orders and the real cost rules. Counts labelled as observations come from the raw files. We have not yet decided whether Night Owl makes money.

## 1. What did we open?

Imagine someone orders groceries at 2 AM. Each file answers one part of the story.

| Question | File |
|---|---|
| Who signed up? | customers.csv |
| Was this person offered free night delivery? | experiment_assignment.csv |
| Did they order, cancel or receive a refund? | orders.csv |
| Which store handled it, and does it open at night? | stores.csv |
| Which rider is listed? | riders.csv |
| How much does one delivery at 2 AM cost Zippto? | cost_rider_by_hour.csv |
| How much does Zippto keep from groceries, and what does packaging or opening a store cost? | cost_sheet.json |

The JSON file holds **one set of rules**, so one row is correct. The other two files, README.md and questions.md, explain the data and the assignment.

## 2. Why does order volume matter?

Every city has 7 stores, 4 open at night, and 60 registered riders. We cannot tell who worked a particular shift. Each night-enabled store costs ₹2,300 per night even if nobody orders. Across 16 stores that is ₹36,800 per night.

Imagine one store splitting its ₹2,300 bill across its orders.

| Orders that night | Store cost per order |
|---:|---:|
| 100 | ₹23 |
| 10 | ₹230 |
| 0 | There is no order to divide by. The store still costs ₹2,300. |

Bengaluru has 14,374 registered customers, Mumbai 12,641, Gurugram 7,527 and Hyderabad 7,458. More registrations could mean more demand. We need actual night orders to tell which stores cover their bills.

## 3. Follow the money on one order

Someone buys ₹500 of groceries with a ₹50 discount at 2 AM. GMV means the value of the basket before the discount. The cost sheet says Zippto keeps 22% of the discounted amount toward its expenses. That gives ₹450 × 22% = ₹99.

| What happens | Customer pays the night fee | Free night delivery |
|---|---:|---:|
| Zippto's share of the groceries | ₹99 | ₹99 |
| Add the customer's delivery fee | +₹25 | ₹0 |
| Net revenue | ₹124 | ₹99 |
| Pay for the rider | −₹58 | −₹58 |
| Pay for packaging | −₹7 | −₹7 |
| **Left to cover the store bill** | **₹59** | **₹34** |

The rider costs ₹58 **per order** from midnight until 4 AM, ₹42 from 4–6 AM and 10 PM–midnight, and ₹34 from 6 AM–10 PM. Free delivery means the customer pays no delivery fee. Zippto still pays the rider.

After subtracting the store bill, the amount left is the night contribution under the challenge's rules. Other company expenses are outside this calculation.

## 4. How can free delivery attract more orders but lose money?

Continue with the same imaginary store. Assume every basket looks like the example above and there are no refunds.

| Hypothetical night | Before the store bill | After paying ₹2,300 |
|---|---:|---:|
| 50 orders paying the fee | 50 × ₹59 = ₹2,950 | **+₹650** |
| 60 orders with free delivery | 60 × ₹34 = ₹2,040 | **−₹260** |

The store delivered ten more orders but ended up ₹910 worse off. That is why Growth and the CFO can both have a point. **The real experiment must tell us whether extra demand makes up for the lost fees.** Actual stores serve both groups, so charge each store-night only once.

### What did Zippto actually do?

On 28 September 2026, Zippto assigned customers to two groups. The brief says the assignment was random. We still need to check whether the groups looked similar beforehand.

| Group | Customers | What we saw on delivered orders after launch |
|---|---:|---|
| Control | 20,902 | Regular price, ₹25 at night |
| Free delivery | 21,098 | ₹0 at night |

Both groups paid ₹15 during the day in the preliminary check. We treated app times as Indian local time and converted UTC times. Seeing that the offer was applied does not tell us whether it changed behaviour.

### Why count people who never bought anything?

Imagine 10 people receive the offer. Two people place 3 orders each. Eight order nothing.

- **Conversion** asks how many people tried it. 2 out of 10 = 20%.
- **Orders per assigned user**, the measure in Q12, asks how much demand came from everyone offered the deal. 6 ÷ 10 = 0.6.
- **Orders per buyer** asks how often buyers ordered. 6 ÷ 2 = 3. Using 3 for Q12 would leave out everyone the offer failed to attract.

In the real files, 42,000 customers signed up across 400 different dates. Across all 16 weeks, 1,598 had no order record and 68 more had records but no delivery. That makes 1,666 without a delivery. These counts cover all hours. We still need to count people without a **night** delivery after launch separately.

We will compare how many people ordered, how often, how much they spent and how much money was left. We will also check whether any increase lasted across the weeks and how uncertain the estimate is.

## 5. Why can't we just count the rows?

The order file contains 340,249 records. Think of it as a history of events. A cancelled order, a refund and a completed delivery mean different things.

| What we saw | Why it matters |
|---|---|
| 321,328 delivery rows, 8,793 cancellations and 10,128 refunds | The delivery count still includes test records and repeats. It is too early to call it the final order count. |
| 3,702 repeated ID occurrences but only 1,133 exact copies | The same purchase can look different if one copy says BLR or uses a different clock. Check whether it really is the same purchase before removing a row. |
| 917 test rows, including 17 repeated occurrences | A test purchase is artificial. If we subtract both totals blindly, we may subtract the same row twice. |
| 13 city labels for four cities | BLR, Bangalore and Bengaluru can refer to the same place. Check the store ID so sales go to the right city. |
| 102,224 rows use UTC | 9 PM UTC on 27 September is 2:30 AM in India on launch day. Reading the wrong clock changes both the day and whether the order qualifies. |
| Refund IDs end in -R | If a ₹500 delivery later has a −₹100 refund, net sales are ₹400. Count one delivery and keep the refund. Subtracting a negative again would incorrectly give ₹600. |
| 18,921 missing delivery times | Exactly the cancellations and refunds. A blank here does not mean delivery took zero minutes. |
| 280,899 missing promo codes | None of those rows had a positive discount. A blank can make sense when no offer was used. |

## 6. What remains, and why?

**We have enough information to begin cleaning.** The remaining checks protect specific business decisions.

1. **Put events on the right clock.** Confirm the app uses Indian time and check the final date. No 4–6 AM deliveries appeared in the preliminary post-launch check. A rate in the cost file alone does not prove a store was open.
2. **Count each purchase once.** Keep a record of how many rows each rule affects. Link refunds back to real deliveries and check amounts before calculating sales.
3. **Judge service fairly.** A 12-minute delivery is late if promised in 10 minutes, but on time if promised in 15. Both promises appear in the data.
4. **Include quiet nights.** A report built only from orders misses a store that opened and sold nothing. Count every eligible store-night, then check that the total bill is complete.
5. **Answer the two decisions separately.** Use cleaned orders and costs to assess night delivery. Use the assigned groups to assess the offer. Higher order counts alone cannot answer either question.

## Where to find the code

Open the [consolidated notebook](../notebooks/01_exploratory_data_analysis.ipynb) to review the exploration step by step. Alternatively, run `.\.venv\Scripts\python.exe src/profile_data.py` from the repository to print the main checks. See the [detailed notes](exploration_notes.md) and [audit](cleaning_audit.md) for the evidence.
