# F1 Cluster Narratives — Set A · KMeans · k=3

Clusters were formed on the 3 RFM features (recency_days, frequency, monetary). Profiles below describe the resulting groups using the full customer feature matrix (RFM + behavioral + return).

## Cluster-level statistics (means)

| cluster   |       n |      % |   recency_days |   frequency |   monetary |   avg_order_value |   avg_basket_size |   unique_products |   active_months |   return_rate_rows |   return_rate_value |
|:----------|--------:|-------:|---------------:|------------:|-----------:|------------------:|------------------:|------------------:|----------------:|-------------------:|--------------------:|
| Cluster 0 | 1820.00 |  31.10 |         470.98 |        1.77 |     538.75 |            309.58 |            231.11 |             30.77 |            1.59 |               0.03 |                0.02 |
| Cluster 1 | 1732.00 |  29.60 |          60.53 |       15.48 |    8204.01 |            534.46 |            340.72 |            178.28 |            9.64 |               0.03 |                0.03 |
| Cluster 2 | 2300.00 |  39.30 |          89.91 |        2.85 |     816.93 |            322.22 |            200.66 |             50.52 |            2.57 |               0.02 |                0.02 |
| OVERALL   | 5852.00 | 100.00 |         199.73 |        6.25 |    2916.75 |            381.10 |            251.58 |             82.19 |            4.36 |               0.03 |                0.02 |


## Distinctiveness — z-scores vs overall average

| feature                |   Cluster 0 |   Cluster 1 |   Cluster 2 |
|:-----------------------|------------:|------------:|------------:|
| recency_days           |        1.30 |       -0.67 |       -0.53 |
| frequency              |       -0.35 |        0.72 |       -0.27 |
| monetary               |       -0.17 |        0.37 |       -0.15 |
| avg_order_value        |       -0.06 |        0.13 |       -0.05 |
| avg_basket_size        |       -0.01 |        0.06 |       -0.04 |
| unique_products        |       -0.44 |        0.82 |       -0.27 |
| active_months          |       -0.62 |        1.17 |       -0.40 |
| tenure_days            |       -0.82 |        1.05 |       -0.14 |
| avg_interpurchase_days |        0.86 |       -0.62 |       -0.21 |
| cancel_count           |       -0.21 |        0.46 |       -0.18 |
| cancelled_revenue      |       -0.05 |        0.12 |       -0.05 |
| return_rate_rows       |        0.01 |        0.07 |       -0.06 |
| return_rate_value      |        0.00 |        0.07 |       -0.05 |
| net_monetary           |       -0.17 |        0.37 |       -0.14 |
| is_uk                  |        0.05 |       -0.02 |       -0.03 |


## Per-cluster narrative

### Cluster 0
- **Size:** 1,820 customers (31.1% of universe).
- **RFM means:** recency 471 d · frequency 1.8 · monetary £539.
- **Behavioral means:** AOV £310 · basket 231 items · 31 unique products · active in 1.6 months · tenure 61 d.
- **Returns:** return rate 0.026 by row, 0.023 by value.
- **Most distinctive features:** recency_days (z=+1.30), avg_interpurchase_days (z=+0.86), tenure_days (z=-0.82), active_months (z=-0.62), unique_products (z=-0.44).

### Cluster 1
- **Size:** 1,732 customers (29.6% of universe).
- **RFM means:** recency 61 d · frequency 15.5 · monetary £8204.
- **Behavioral means:** AOV £534 · basket 341 items · 178 unique products · active in 9.6 months · tenure 545 d.
- **Returns:** return rate 0.030 by row, 0.027 by value.
- **Most distinctive features:** active_months (z=+1.17), tenure_days (z=+1.05), unique_products (z=+0.82), frequency (z=+0.72), recency_days (z=-0.67).

### Cluster 2
- **Size:** 2,300 customers (39.3% of universe).
- **RFM means:** recency 90 d · frequency 2.9 · monetary £817.
- **Behavioral means:** AOV £322 · basket 201 items · 51 unique products · active in 2.6 months · tenure 238 d.
- **Returns:** return rate 0.022 by row, 0.019 by value.
- **Most distinctive features:** recency_days (z=-0.53), active_months (z=-0.40), frequency (z=-0.27), unique_products (z=-0.27), avg_interpurchase_days (z=-0.21).
