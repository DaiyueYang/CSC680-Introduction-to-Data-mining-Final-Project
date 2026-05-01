---
title: "Customer Segmentation in Online Retail II"
subtitle: "RFM, Behavioral Features, and Clustering Model Comparison"
author: "Data Mining Final Project"
date: "April 2026"
---

## Objective

- Discover meaningful customer groups from transaction history.
- Test whether classic RFM is enough for useful segmentation.
- Compare expanded behavioral and return-related features against RFM.
- Select a model that is quantitatively defensible and business-interpretable.

::: notes
Good morning everyone. Today I will present my data mining project on customer segmentation using the Online Retail II dataset. The main goal is to find meaningful customer groups from transaction history, and to test whether classic RFM features are enough, or whether behavioral and return-related features improve the segmentation.
:::

## Dataset

- Source: UCI Online Retail II dataset.
- Period: 1 Dec 2009 to 9 Dec 2011.
- Raw data: 1,067,371 line-item rows.
- Business context: UK-based online retailer selling gifts and household products.
- Analysis level: customer-level aggregation from invoice line items.

| Cleaned result | Value |
|---|---:|
| Cleaned rows | 797,677 |
| Valid purchase rows | 776,589 |
| Cancellation rows | 18,220 |
| Customers | 5,852 |
| Valid purchase revenue | GBP 17.07M |

::: notes
The dataset records invoice-level transactions from a UK-based online retailer. Each row is one product line inside an invoice, so the first step was to clean and aggregate the data to the customer level.
:::

## Cleaning Strategy

- Removed exact duplicates and bad-debt adjustment records.
- Dropped rows without customer IDs.
- Removed customers with no valid purchases.
- Kept cancellation records with flags instead of deleting them.
- Preserved transparent row accounting throughout the pipeline.

| Step | Rows removed |
|---|---:|
| Exact duplicates | 34,335 |
| Bad-debt adjustments | 6 |
| Missing customer ID | 235,145 |
| Zero-valid-purchase customers | 208 |

::: notes
During cleaning, I removed exact duplicates, bad-debt adjustment records, rows without customer IDs, and customers with no valid purchases. I kept cancellation records with a flag instead of deleting them, because return behavior was part of the research question.
:::

## Feature Sets

| Set | Variables | Purpose |
|---|---|---|
| A | Recency, frequency, monetary | Classic RFM baseline |
| B | Set A plus order value, basket size, product variety, active months, tenure, interpurchase time | Behavioral expansion |
| C | Set B plus cancellation count, cancelled revenue, return rates, UK flag | Return and geography expansion |

::: notes
I built three nested feature sets. Set A contains classic RFM. Set B adds behavioral features. Set C adds return and geography features.
:::

## Controlled Comparison

- All sets use the same 5,852 customers.
- This makes the comparison controlled: changes come from features, not sample size.
- The experiment asks whether added variables improve structure among the same customers.

::: notes
All three sets use the same customer universe, so the comparison is controlled. This helps separate feature effects from sample effects.
:::

## Why Preprocessing Matters

![](outputs/figures/03_eda_customer_histograms.png){width=92%}

::: notes
Customer behavior is highly skewed. For example, the mean monetary value is much larger than the median, and the largest customer is above 580,000 pounds. I used log transformation, winsorization, and standard scaling so that extreme customers would not dominate distance calculations.
:::

## Modeling Design

- Task type: unsupervised clustering.
- Algorithms: KMeans, Ward hierarchical clustering, Gaussian Mixture Models.
- Feature sets: A, B, and C.
- Cluster counts: k = 2 to 10.
- Total clustering runs: 81.
- Evaluation: Silhouette, Calinski-Harabasz, Davies-Bouldin, ARI, and NMI.

::: notes
This is an unsupervised learning task, so there is no ground-truth label and no classification accuracy. I compared three clustering methods on all three feature sets, with k from 2 to 10, producing 81 clustering runs.
:::

## Metric Results

![](outputs/figures/06_curve_silhouette.png){width=94%}

::: notes
The strongest practical result was Set A, using KMeans with k equals 3. RFM performs better than the expanded feature sets under the selected compactness-oriented metrics. Extra features are useful for profiling, but they do not automatically create cleaner clusters.
:::

## Selected Model

**Final choice: Set A + KMeans + k = 3**

| Metric | Value | Direction |
|---|---:|---|
| Silhouette | 0.4038 | Higher is better |
| Calinski-Harabasz | 6413.05 | Higher is better |
| Davies-Bouldin | 0.8730 | Lower is better |

::: notes
The strongest practical result was Set A, using KMeans with k equals 3. The metrics are strong, and the solution remains simple enough to explain.
:::

## Why k = 3

- k = 2 has slightly higher silhouette.
- k = 3 is more useful because it separates recent casual customers from truly dormant customers.
- KMeans and Ward agree reasonably well at k = 3: ARI = 0.6101, NMI = 0.6385.

::: notes
The k equals 3 model does not win every single metric. For example, k equals 2 has a slightly higher silhouette score. But k equals 3 gives a better balance between quantitative quality and business usefulness.
:::

## Final Segments

| Segment | Customers | Share | Mean recency | Mean frequency | Mean monetary | Revenue share |
|---|---:|---:|---:|---:|---:|---:|
| Dormant One-time Trialists | 1,820 | 31.1% | 471 days | 1.8 | GBP 539 | 5.7% |
| High-Value Loyal Customers | 1,732 | 29.6% | 61 days | 15.5 | GBP 8,204 | 83.2% |
| Recent Casual Shoppers | 2,300 | 39.3% | 90 days | 2.9 | GBP 817 | 11.0% |

::: notes
The final model has three clusters. Cluster 0 is Dormant One-time Trialists. Cluster 1 is High-Value Loyal Customers. Cluster 2 is Recent Casual Shoppers. The high-value loyal group contains only 29.6 percent of customers but contributes more than 83 percent of valid purchase revenue.
:::

## Cluster Structure

![](outputs/figures/07_combined_F1_A_kmeans_k3.png){width=94%}

::: notes
This figure shows the final k equals 3 RFM segmentation in PCA and UMAP views. The goal is not perfect visual separation in two dimensions, but the plot supports the idea that the three groups capture a meaningful customer structure.
:::

## Segment Profiles

![](outputs/figures/07_f1_zscore_heatmap.png){width=76%}

::: notes
The heatmap profiles the clusters relative to the overall mean. Dormant trialists have very high recency and low activity. Loyal customers have high frequency, monetary value, tenure, product variety, and active months. Recent casual shoppers are more recent than dormant customers but still low in frequency and spending.
:::

## Business Recommendations

| Segment | Recommended action |
|---|---|
| Dormant One-time Trialists | Use low-cost reactivation; investigate acquisition quality. |
| High-Value Loyal Customers | Prioritize retention, loyalty benefits, service quality, and behavior monitoring. |
| Recent Casual Shoppers | Encourage second purchases through recommendations, reminders, and incentives. |

::: notes
From a business perspective, each segment suggests a different action. Dormant customers should not receive expensive repeated campaigns. Loyal customers deserve retention attention. Recent casual shoppers are reachable and can be converted before they become dormant.
:::

## Key Takeaways

- A simple RFM-based KMeans model produced the clearest actionable segmentation.
- More features did not automatically improve clustering quality.
- Behavioral and return features are still useful for profiling and interpretation.
- Future work should validate clusters against future purchases, churn, or campaign response.

::: notes
In conclusion, this project shows that a simple RFM-based KMeans model can produce a clear, useful, and reproducible customer segmentation. The main contribution is both the final three-cluster segmentation and the evidence-based comparison showing why the simple model is the most appropriate choice for this dataset.
:::
