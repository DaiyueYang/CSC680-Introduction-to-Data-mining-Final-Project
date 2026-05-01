# Presentation Script: Customer Segmentation in Online Retail II

## [Slide 1 — Title]

Good morning everyone. Today I will present my data mining final project: Customer Segmentation in Online Retail II, using RFM, behavioral features, and a clustering model comparison.

## [Slide 2 — Objective]

The goal of this project is to discover meaningful customer groups from transaction history. Specifically, I want to test whether classic RFM features are enough, or whether adding behavioral and return-related features improves the segmentation. This is an unsupervised learning task, so there is no ground-truth label such as churn, lifetime value, or marketing response, and I do not report classification accuracy. Instead, the objective is to find segments that are quantitatively defensible and useful for business interpretation.

## [Slide 3 — Dataset]

The dataset comes from the UCI Online Retail II repository. It records invoice-level transactions from a UK-based online retailer that sells gifts and household products, between December 1st, 2009 and December 9th, 2011. The raw file has about 1.07 million line-item rows. Each row is one product line inside an invoice, so the first step was to clean the data and aggregate it to the customer level. After cleaning, we have 797,677 rows, 776,589 valid purchase rows, 18,220 cancellation rows, and 5,852 customers, with a total valid purchase revenue of about 17.07 million pounds.

## [Slide 4 — Cleaning Strategy]

During cleaning, I removed 34,335 exact duplicates, 6 bad-debt adjustment records, 235,145 rows without customer IDs, and 208 customers with no valid purchases. I kept cancellation records with a flag instead of deleting them, because return behavior was part of the research question. Throughout the pipeline I preserved transparent row accounting, so every number above can be traced step by step.

## [Slide 5 — Feature Sets]

I built three nested feature sets. Set A contains classic RFM: recency, frequency, and monetary value. Recency is days since the last valid purchase, frequency is the number of valid purchase invoices, and monetary value is total valid purchase revenue. Set B adds behavioral features such as average order value, basket size, product variety, active months, tenure, and average interpurchase time. Set C further adds return and geography features, including cancellation count, cancelled revenue, return rates, and a UK flag.

## [Slide 6 — Controlled Comparison]

All three sets use exactly the same 5,852 customers. This makes the comparison controlled: any change in cluster quality comes from the added features, not from a change in sample size. The experiment directly asks whether the added variables improve the structure among the same customer population.

## [Slide 7 — Why Preprocessing Matters]

Preprocessing was important because customer behavior is highly skewed. For example, the mean monetary value is about 2,917 pounds, but the median is only 856 pounds, and the largest customer spends more than 580,000 pounds. As shown in the histograms, most features have long right tails. I therefore used log transformation, winsorization, and standard scaling for skewed variables, so that a few extreme customers would not dominate the distance calculations.

## [Slide 8 — Modeling Design]

On the modeling side, I compared three clustering algorithms: KMeans, Ward hierarchical clustering, and Gaussian Mixture Models. Each algorithm was tested on all three feature sets, with k from 2 to 10, producing 81 clustering runs in total. I evaluated them using Silhouette score, Calinski-Harabasz index, and Davies-Bouldin index for internal quality, and used ARI and NMI to compare cluster assignments across methods and feature sets.

## [Slide 9 — Metric Results]

The silhouette curve on this slide summarizes the key finding: under the selected compactness-oriented metrics, Set A actually performs better than the expanded feature sets. Adding behavioral features reduced the selected KMeans silhouette from 0.4038 to 0.3221, and adding return and geography features reduced it further to 0.2799. This does not mean the extra features are useless — they are still valuable for profiling — but they did not automatically create cleaner clusters.

## [Slide 10 — Selected Model]

Based on the metric comparison, the final choice is Set A plus KMeans with k equals 3. Its silhouette score is 0.4038, Calinski-Harabasz index is 6,413.05, and Davies-Bouldin score is 0.8730. The silhouette and Calinski-Harabasz are both the highest among the 81 runs in their direction, and Davies-Bouldin is low, so the solution is both quantitatively strong and simple enough to explain to a business audience.

## [Slide 11 — Why k = 3]

The k equals 3 model does not win every single metric. For example, k equals 2 has a slightly higher silhouette score. But k equals 3 gives a better balance between quantitative quality and business usefulness, because it separates recent casual customers from truly dormant customers, which are two very different business situations. The choice is also supported by cross-method agreement: at k equals 3, KMeans and Ward hierarchical clustering agree reasonably well, with ARI equal to 0.6101 and NMI equal to 0.6385.

## [Slide 12 — Final Segments]

The final model has three clusters. Cluster 0, Dormant One-time Trialists, contains 1,820 customers, or 31.1% of the base, with an average recency of about 471 days and only 5.7% of total revenue. Cluster 1, High-Value Loyal Customers, has 1,732 customers, 29.6% of the base, but contributes 83.2% of valid purchase revenue, with an average frequency of 15.5 orders and an average monetary value of about 8,204 pounds — this is the commercial backbone of the retailer. Cluster 2, Recent Casual Shoppers, has 2,300 customers, 39.3% of the base, with an average recency of about 90 days but still low frequency and spending; they are not loyal yet but they are still reachable.

## [Slide 13 — Cluster Structure]

This figure projects the final RFM segmentation into two-dimensional PCA and UMAP views. The goal is not perfect visual separation in two dimensions, because clustering happened in the full feature space. The plot mainly supports the idea that the three groups capture a meaningful, smoothly separated structure rather than arbitrary slices of a single blob.

## [Slide 14 — Segment Profiles]

The heatmap profiles each cluster relative to the overall mean, using z-scores. Dormant trialists are strongly above average on recency but below average on almost everything else. Loyal customers are strongly above average on frequency, monetary value, tenure, product variety, and active months. Recent casual shoppers sit between the two: more recent than dormant customers, but still low in frequency and spending. This profile is what makes the three-cluster solution directly interpretable for marketing.

## [Slide 15 — Business Recommendations]

Each segment suggests a different action. For Cluster 0, the retailer should use low-cost reactivation and investigate acquisition quality, rather than spending heavily on repeated campaigns. For Cluster 1, the priority should be retention, loyalty benefits, service quality, and monitoring sudden changes in behavior, because this small group drives most of the revenue. For Cluster 2, the opportunity is conversion through recommendations, reminders, and second-purchase incentives, before these customers turn dormant.

## [Slide 16 — Key Takeaways]

To summarize: a simple RFM-based KMeans model produced the clearest actionable segmentation on this dataset; more features did not automatically improve clustering quality; and the extra behavioral and return features are still useful for profiling, even though they did not win on the internal metrics. Future work should validate the clusters against future purchases, churn, or campaign response, run sensitivity analysis on preprocessing, model return behavior in more detail, and sub-segment the high-value loyal cluster, since it contains only 29.6% of customers but generates over 83% of revenue. Thank you — I am happy to take any questions.
