# Phase 3 — Transaction-Level EDA Findings

Data source: `data/interim/transactions_valid.parquet` (776,589 rows) and
`data/interim/transactions_cancellations.parquet` (18,220 rows).
Figures referenced below live in `outputs/figures/`.

## Section 1 — Descriptive statistics

Scale of the cleaned data:

| Metric | Value |
|---|---:|
| Valid-purchase rows | 776,589 |
| Cancellation rows | 18,220 |
| Unique valid invoices | 36,604 |
| Unique customers | 5,852 |
| Unique products (StockCodes) | 4,622 |
| Date range | 2009-12-01 → 2011-12-09 |
| Total valid revenue | £17,068,808.72 |

Per-variable central tendency and dispersion (valid purchases):

| Variable | Median | Mean | 99% | Max | Skew |
|---|---:|---:|---:|---:|---:|
| Quantity | 6.0 | 13.5 | 144 | 80,995 | **400.6** |
| Price | £1.95 | £2.94 | £12.75 | £649.50 | **32.8** |
| Line revenue | £12.45 | £21.98 | £201.60 | £168,470 | **592.8** |

**Interpretation.** Typical line items are small (6 units, ~£12) but every variable is extremely right-skewed: a handful of bulk orders dominate the means. Medians and means differ by roughly 2× for price and revenue, and by more for quantity. Any customer-level metric built on these raw variables will be distorted by a few outlier rows, so `log1p` transformation and/or winsorization at the feature stage is mandatory.

## Section 2 — Distributions

Figures: `03_eda_dist_quantity.png`, `03_eda_dist_price.png`, `03_eda_dist_line_revenue.png`. Each shows a linear histogram (trimmed 1–99%) alongside a `log1p` histogram.

**Interpretation.**
- `quantity`: the linear plot is a sharp spike at ≤10 with a long tail to 80,995. The `log1p` view is roughly bimodal-ish, peaking around log1p≈2 (~7 units).
- `price`: nearly degenerate on the linear plot (almost all < £10). Log form reveals a well-shaped distribution peaking around £1–£3.
- `line_revenue`: the worst offender (skew ≈ 593). Log form gives a roughly unimodal bell centered near log1p≈2.5 (~£11).

All three variables behave log-normally. The customer-level features (`Monetary`, `avg_basket_value`, `avg_basket_size`, `unique_products`) derived from these will inherit the skew and need the same treatment.

## Section 3 — Time-based summaries

Figures: `03_eda_time_daily_lineitems.png`, `03_eda_time_daily_invoices.png`, `03_eda_time_daily_revenue.png`, `03_eda_time_monthly.png`, `03_eda_time_weekday_hour_heatmap.png`. Monthly aggregate saved to `outputs/tables/phase3_monthly_activity.csv`.

**Interpretation.**
- Clear seasonal pattern — both years show a **Oct–Nov spike** in line items, invoices, revenue, and active customers:
  - 2010 Nov: 58,717 line items, £1.156M revenue, 1,606 active customers.
  - 2011 Nov: 62,938 line items, £1.137M revenue, 1,660 active customers.
  The lift is clearly pre-Christmas wholesale demand.
- Baseline months (Jan–Aug) run at ~20k–30k line items, ~£500k–£650k revenue, ~700–1,000 active customers.
- 2011-12 is intentionally truncated (data ends 2011-12-09), so the low December 2011 numbers are artefactual — I will not treat them as a decline.
- Weekday × hour heatmap reproduces the Phase 1 finding: **Saturday is effectively a closed day** (~400 rows total vs 150k–200k other days), and business activity concentrates 9 AM – 5 PM. This is a constraint for any "active-weeks" or "interpurchase-interval" feature built later.

**Implication for clustering.** Because the two-year window spans two Nov peaks, Recency-based features are not biased by an end-of-window holiday spike. The snapshot date (2011-12-10) sits right after the truncated spike, so customers who bought in Nov 2011 will register as very recent.

## Section 4 — Return / cancellation patterns

Headline figures:

| Metric | Value |
|---|---:|
| Cancellation rows | 18,220 |
| Valid-purchase rows | 776,589 |
| Cancellation rate (by row) | **2.29%** |
| Cancellation abs value | £961,593 |
| Valid purchase value | £17,068,809 |
| Cancellation rate (by value) | **5.63%** |
| Customers with ≥1 cancellation | 2,496 / 5,852 (**42.7%**) |

Figures: `03_eda_returns_monthly_count.png`, `03_eda_returns_monthly_rate.png`, `03_eda_returns_top_products.png`, `03_eda_returns_per_customer.png`. Monthly series saved to `phase3_monthly_cancel_vs_valid.csv`; top-cancelled products to `phase3_top_cancelled_products.csv`.

**Interpretation.**
- Cancellations are 2.29% of rows but **5.63% of value** — returns skew toward higher-ticket items. This is the single most important observation for RQ2 (behavioral features improving segmentation): return value is a meaningfully different signal from return count.
- **42.7% of customers have at least one cancellation.** This is a large enough share that `has_cancellation` (binary), `cancel_count`, `return_rate`, and `cancelled_revenue` will all show useful variance across customers in Set C.
- Monthly cancellation count roughly tracks valid-purchase volume (peaks in Oct–Nov), but the **cancellation row rate** (`returns_monthly_rate`) is not flat — it spikes around the holiday peaks, which is informative business context.
- Top cancelled StockCodes are dominated by a handful of products that also happen to be among the top sellers — not a pathology, just co-scaling with volume.

## Consequences for Phase 4 / feature engineering

1. **Log-transform** `monetary`, `avg_basket_value`, `avg_basket_size`, `unique_products`, `frequency`, and the cancellation-value features. `recency_days` is naturally bounded, but its own distribution should still be checked.
2. **Winsorize** at 1st/99th percentile on the log-transformed features before scaling — medians are robust, the extreme tail rows would otherwise still dominate the scaler.
3. **Return signal is non-trivial** — 42.7% coverage of customers justifies Set C as a genuine upgrade rather than a redundant add-on.
4. **Saturday closure + holiday spike** should be kept in mind when interpreting `avg_interpurchase_days` — skipping Saturdays compresses the effective cadence.
