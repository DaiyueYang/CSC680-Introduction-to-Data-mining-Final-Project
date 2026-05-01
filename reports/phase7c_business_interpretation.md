# Business Interpretation of the F1 Segmentation

> Finalist: Feature Set A (RFM only) · KMeans · k = 3.
> Source: [outputs/tables/phase7b_cluster_profile_F1.csv](../outputs/tables/phase7b_cluster_profile_F1.csv).

The three clusters admit clear business-facing names. Below, each cluster is
named, justified against its profile statistics, and paired with the strategies
where it is most actionable. Labels from the project brief that are *not*
supported by the data (for example "High-Return-Risk Customers") are
deliberately not applied — see the final sub-section for why.

## Cluster 0 — "Dormant One-time Trialists"
**Size:** 1,820 customers (31.1% of the base) · **Revenue share:** ≈ 5.7%.

The profile is almost definitional: mean recency **471 days** (z = +1.30),
frequency **1.8 orders**, total spend **£539**, tenure under a year, active in
only **1.6 months** on average, and only 31 unique products purchased. These
customers made one or two early purchases and never returned. Because the
feature pipeline imputed `avg_interpurchase_days` with recency for
single-order buyers, the elevated value on that feature (z = +0.86) is
consistent with the same underlying fact rather than a second signal.

**Business implications**
- **Reactivation first, retention never.** A single, low-cost re-engagement
  touch (targeted offer, personalised recommendation based on their original
  purchase) is defensible because the marginal cost per contact is low.
  Repeated investment is unlikely to clear ROI given the observed 5.7%
  revenue share and absent re-purchase signal.
- **Diagnose acquisition quality.** If a disproportionate share of this
  cluster's "first purchase" dates cluster around historical promotions or
  seasonal peaks, that indicates the acquisition engine was ephemeral rather
  than broken experience — a different remediation.
- **No upsell action.** Cross-sell emails based on past behavior are low-yield
  because past behavior is sparse (often a single order).
- **No risk monitoring required.** The damage — customer inactivity — has
  already happened; no operational metric on this cluster should drive
  intervention.

## Cluster 1 — "High-Value Loyal Customers"
**Size:** 1,732 customers (29.6% of the base) · **Revenue share:** ≈ 83.3%.

This is the commercial backbone of the business. Recency is short (**61
days**, z = −0.67), frequency is **15.5 orders** (z = +0.72), total spend is
**£8,204** (z = +0.37 on log-scaled monetary — equivalent to ~2.8× the overall
mean in raw units), active months sit at **9.6** (z = +1.17), and customers
purchase across **178 unique products** on average (z = +0.82). Tenure is
long (z = +1.05). The label is supported not by one feature but by the
combined z-score pattern: every engagement dimension — breadth, depth, rhythm,
duration — is materially above the overall average.

Note that `avg_order_value` (z = +0.13) and `avg_basket_size` (z = +0.06) are
only marginally elevated. **What differentiates this group is not bigger
individual orders but a much larger number of orders across much longer
relationships.** It is worth stating this explicitly: the headline value is
cumulative engagement, not big single baskets.

**Business implications**
- **Retention is the primary strategy.** Because ~83% of revenue passes
  through this cluster, churn here is the single highest-cost commercial
  event in the customer base. Retention programs (loyalty tiers, early
  access, invitation-only events) are justifiable with significant CAC
  headroom.
- **Account management for the heavy tail.** The cluster almost certainly
  contains a mixture of steady retail loyalists and a smaller number of
  true wholesale accounts (consistent with the well-known wholesale
  customers in the Online Retail II dataset). Dedicated account coverage
  for the top ~100 by monetary is likely ROI-positive.
- **Upsell by breadth, not by size.** Because AOV is only marginally above
  average, the upsell lever is not "bigger baskets" but **additional
  catalog exposure** — new-arrivals previews, complementary-category
  suggestions, volume-tiered pricing on categories they have not yet
  explored.
- **Risk monitoring on returns.** Although this cluster's return rate is
  only marginally higher than average (z = +0.07), their absolute cancel
  count is elevated (z = +0.46 on log scale) simply because they buy more.
  A **sudden change** in this cluster's monthly return rate is an operational
  early-warning worth alerting on — it precedes attrition more reliably than
  recency alone at this engagement level.
- **Sub-segmentation opportunity.** The spread within Cluster 1 is wide
  (monetary runs from the low four-figures to the mid six-figures). A
  follow-on k = 5 or k = 6 analysis could separate wholesalers from
  heavy-retail loyalists for more targeted CRM. This is scope beyond the
  current project but a defensible recommendation.

## Cluster 2 — "Recent Casual Shoppers"
**Size:** 2,300 customers (39.3% of the base) · **Revenue share:** ≈ 11.0%.

The largest cluster by count but a minor share of revenue. The signature is a
short recency (**90 days**, z = −0.53) combined with low frequency (**2.9
orders**), modest total spend (**£817**), only **2.6 active months**, and
**51 unique products**. Unlike Cluster 0, they are reachable — they bought
recently. Unlike Cluster 1, they haven't demonstrated sustained engagement.

This is the classic "new or light" segment: some are first-time customers
still in their first post-purchase window, some are genuinely low-intensity
repeat buyers. Without additional features (customer age, acquisition channel,
first-purchase date relative to snapshot) the two sub-groups cannot be
separated in the current feature set.

**Business implications**
- **Nurture and conversion is the primary strategy.** Moving even a tenth of
  this cluster into Cluster-1-like behavior would roughly double their
  revenue contribution. Welcome sequences, category recommendations derived
  from their few prior purchases, and time-bounded offers aimed at
  establishing a second-month purchase are the natural levers.
- **Prevent slippage into Cluster 0.** Without engagement, many of these
  customers will drift into dormancy as their recency grows. Monitoring
  the monthly count of customers whose recency crosses the 180-day
  threshold is a concrete operational metric directly tied to avoiding
  churn.
- **Moderate upsell.** Targeted promotions to raise AOV or basket size have
  some room to move because both are close to the overall mean; the lift is
  incremental rather than transformational.
- **Retention is secondary.** Customers in this cluster are not yet
  established enough to warrant retention-style spend; conversion comes
  first.

## A label we deliberately did *not* apply: "High-Return-Risk Customers"

The project brief suggested "high-return-risk customers" as one example of a
business label. The data does not support that label as a cluster-level
description. Return-rate statistics are nearly indistinguishable across the
three clusters:

| Cluster | `return_rate_rows` mean | `return_rate_value` mean | z-score |
|---|---:|---:|---:|
| Cluster 0 | 0.026 | 0.023 | +0.01 / 0.00 |
| Cluster 1 | 0.030 | 0.027 | +0.07 / +0.07 |
| Cluster 2 | 0.022 | 0.019 | −0.06 / −0.05 |
| Overall | 0.026 | 0.022 | — |

The spread is within ±0.1 standard deviation in every case. Return behaviour
in this dataset is a **within-cluster** phenomenon rather than a
between-cluster one — there are return-prone customers inside each segment,
but no segment is defined by return propensity. Attempting to force a
"return-risk" cluster label would overstate the evidence.

For operational purposes, a **return-propensity flag** maintained as a
customer-level overlay (independent of the RFM segmentation) is the
appropriate treatment.

## Bringing it back to the research questions

- **RQ1 (can RFM alone identify meaningful groups?).** Yes. The three-way
  partition into Dormant Trialists, Loyal High-Value Customers, and Recent
  Casual Shoppers is interpretable, internally consistent, and maps to
  distinct commercial actions.
- **RQ2 (do behavioral/return features improve stability or
  interpretability?).** Not on this data. Adding those features produced
  weaker internal metrics (silhouette 0.32 → 0.28 on Sets B → C) and
  collapsed the optimal k to 2, losing the three-segment story. Return
  behaviour in particular does not differentiate segments at the cluster
  level.
- **RQ3 (consistency across methods?).** The parallel Set A + Ward + k = 3
  finalist uses the same geometry and will provide the direct ARI / NMI
  comparison — deferred to the next analytical step.

The actionable headline: **30% of customers produce ~83% of revenue**, and a
three-way RFM segmentation isolates that 30% cleanly enough to guide retention,
nurture, and reactivation strategies at the cluster level.
