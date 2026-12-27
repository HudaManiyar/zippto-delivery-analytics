# M4 | Free night delivery experiment

**Free delivery increased order frequency, but the lost fees outweighed the additional demand during the eight weeks observed.** The free-delivery arm generated ₹12.48 less contribution per assigned customer before fixed store costs. The evidence does not support expanding the blanket waiver on that measure alone.

## Who was compared?

All 42,000 customers assigned on 28 September 2026 remain in their original groups, including zero-order customers. The period ends 22 November. Night covers 00:00 up to 04:00 IST. Use delivered orders from M1.

| Group | Assigned | Night buyers | Night orders | Observed fee |
|---|---:|---:|---:|---:|
| Control | 20,902 | 4,426 | 13,589 | ₹25 |
| Free delivery | 21,098 | 4,542 | 15,754 | ₹0 |

The allocation is consistent with a 50/50 split (two-sided p = 0.339). The largest absolute standardized gap across prior orders, prior spending, registration age and city shares was 0.026. These checks support comparability but cannot verify the assignment procedure itself.

## What changed?

Differences are free delivery minus control. The intervals cover absolute differences. The primary outcome matches Q12, with a relative increase of **14.855%**.

| Eight-week measure | Control | Free delivery | Difference | 95% interval | Two-sided p |
|---|---:|---:|---:|---:|---:|
| Night orders per assigned customer | 0.6501 | 0.7467 | +0.0966 | +0.0670 to +0.1262 | <0.001 |
| At least one night order | 21.18% | 21.53% | +0.35 pp | −0.43 to +1.14 pp | 0.377 |
| Average basket per order | ₹474.54 | ₹475.54 | +₹0.99 | −₹4.21 to +₹6.19 | 0.708 |
| Contribution per assigned customer before fixed costs | ₹40.30 | ₹27.82 | −₹12.48 | −₹14.16 to −₹10.80 | <0.001 |

The data do not establish a change in conversion or basket value. The basket comparison reflects the purchases made in each group. The offer can change who buys.

## Did the increase last?

The weekly gap averaged +0.0252 orders per assigned customer in weeks 1–2 and +0.0030 in weeks 7–8. The change was −0.0222 (95% interval −0.0279 to −0.0165, p < 0.001). This is consistent with a fading response. The exploratory comparison cannot establish novelty as the cause or predict behaviour beyond week eight.

## What counts as margin?

Use the M2 revenue rule and subtract rider and packaging expenses. The scheduled store bill is shared across groups and stays fixed under the existing schedule. For the experiment, compare contribution per assigned user before that bill. For accounting, divide each store-night bill across its actual orders. This gives **−₹8.31 per control order and −₹32.91 per free-delivery order** after allocation. These descriptive margins reconcile to the M2 total of −₹631,513.43. Allocation depends on demand in both groups.

## Checks and limitations

The [executed notebook](../notebooks/05_experiment_analysis.ipynb) uses large-sample two-sided tests and 95% intervals at the customer level. AOV uses a ratio of totals with customer-level delta-method uncertainty. Weekly changes are paired within customers. Secondary comparisons are exploratory and unadjusted for multiple tests. Shared capacity could create dependence between customers. The primary analysis covers night purchases. The additional checks below are exploratory. Eight weeks cannot establish long-term retention.

## Additional checks and pricing scenarios

Before launch, 86.82% of the free group and 85.77% of control had bought something (standardized gap 0.031, p = 0.0017). Giving both arms the same share of prior buyers barely changed the gaps. The adjusted estimates were +0.0965 night orders and -INR 12.50 per assigned customer before store costs.

The waiver changed daytime orders by +0.033 per assigned customer (95% interval -0.026 to +0.091). Day and night together yielded INR 7.47 less per assigned customer before fixed costs (95% interval -13.77 to -1.16). These estimates concern the waiver. The launch itself was never randomized.

At the observed 56-night schedule, applying each arm's average night contribution to all 42,000 customers and subtracting the store bill once gives the following eight-week estimates.

| Night pricing | Contribution (INR) | Approximate 95% interval |
|---|---:|---:|
| Actual mixed fees | -631,513 | Observed |
| Everyone pays | -368,266 | -424,489 to -312,042 |
| Everyone gets free delivery | -892,316 | -934,813 to -849,818 |

Restoring fees alone may leave a loss. With regular fees, Bengaluru projects positive, Mumbai is near break-even and Hyderabad and Gurugram remain negative. See notebook sections 8-11 for city estimates, uncertainty and assumptions. The projections assume stable behaviour and fixed capacity. They do not estimate savings from closing stores.
