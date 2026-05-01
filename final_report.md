# Customer Segmentation in Online Retail II Using RFM and Behavioral Features

## 1. Dataset selected

This project uses the **Online Retail II** dataset from the UCI Machine Learning Repository. The data describe invoice-level transactions for a United Kingdom based non-store retail business that mainly sells gifts and household products. The raw Excel workbook contains two sheets, *Year 2009-2010* and *Year 2010-2011*, covering transactions from **1 December 2009** to **9 December 2011**. Before cleaning, the combined file contains **1,067,371 line-item rows**, **53,628 invoice IDs**, **5,942 non-null customer IDs**, and transactions from **43 countries**.

Each row is a product line within an invoice rather than a complete order. The original variables are `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, and `Country`. These fields are enough to build a customer-level view, but they require careful preprocessing. Some invoice numbers beginning with `C` represent cancellations, invoice numbers beginning with `A` represent bad-debt adjustments, and several stock codes such as postage or bank charges are administrative entries rather than normal products. The dataset also contains a sizeable number of rows without a `Customer ID`, which cannot be used for customer segmentation.

The cleaning pipeline was designed to keep the row accounting transparent. It first removed **34,335 exact duplicate rows** when the source-sheet tag was ignored, then removed **6** `A`-prefix bad-debt adjustment rows. It then dropped **235,145 rows** with missing customer IDs after deduplication. A defensive rule for negative quantities without a cancellation invoice prefix removed no additional rows, and a final rule removed **208 rows** belonging to customers who had no valid purchases after filtering. The resulting cleaned transaction table contains **797,677 rows**, or about **74.7%** of the raw rows.

The cleaned data preserve cancellations instead of discarding them. A line is marked as a valid purchase only when it is not a cancellation, not an administrative stock code, has positive quantity, and has positive price. Using this definition, the cleaned data include **776,589 valid purchase rows**, **18,220 cancellation rows**, **36,604 valid-purchase invoices**, **5,852 customers**, **4,622 valid products**, and **GBP 17,068,808.72** in valid purchase revenue. The snapshot date used to calculate recency is **10 December 2011**, one day after the last valid purchase date in the dataset.

Two characteristics of the dataset are especially important for interpreting the results. First, the data are highly skewed. At the customer level, the mean monetary value is **GBP 2,916.75**, while the median is only **GBP 856.02**; the largest customer has monetary value above **GBP 580,000**. The same pattern appears in frequency: the mean is **6.26** valid-purchase invoices, the median is **3**, and the maximum is **373**. This means that a small number of very large customers can strongly influence distance-based clustering unless the preprocessing step controls the tail. Second, customer activity is uneven over time. The data end on 9 December 2011, so the final month is incomplete. This is why recency is calculated from a fixed snapshot date rather than interpreted as a complete December business cycle.

![Figure 1. Customer-level distributions show strong skew in transaction intensity and spending.](../outputs/figures/03_eda_customer_histograms.png)

![Figure 2. Monthly activity shows strong seasonal peaks and a truncated final December.](../outputs/figures/03_eda_time_monthly.png)

The dataset is also geographically concentrated. Most rows and most customers are associated with the United Kingdom, and the feature `is_uk` is therefore a coarse signal rather than a rich geography variable. It is included in Set C because geography could plausibly affect customer behavior, but it should not be overinterpreted. In the final model, the average `is_uk` value is similar across clusters, so geography does not explain the main segmentation.

For modeling, the transaction data were aggregated into three nested customer-level feature sets. **Set A** contains the classic RFM variables: recency in days, purchase frequency, and monetary value. **Set B** adds six behavioral variables: average order value, average basket size, unique products purchased, active months, tenure days, and average interpurchase days. **Set C** adds five return and geography variables: cancellation count, cancelled revenue, return rate by rows, return rate by value, and whether the customer has any United Kingdom purchase history. All three sets use the same **5,852-customer** universe, so differences in clustering results come from the feature definitions rather than from different customer populations.

This nested design is important because it turns the project into a controlled comparison. If Set B or Set C had used a different customer population, any change in clustering quality could have come from the added variables or from the changed sample. By keeping the customer universe fixed, the experiment can ask a cleaner question: does adding these variables improve the structure found among the same customers? In the final results, the answer is mostly no. RFM carries most of the usable segmentation signal, while the expanded features are more helpful for explaining clusters after the fact.

![Figure 3. Correlation among customer-level features after transformation. Several behavioral features largely restate engagement size.](../outputs/figures/03_eda_customer_correlation.png)

## 2. Task addressed

The project addresses an unsupervised customer segmentation task. The goal is not to predict a label supplied by the dataset, because no churn label, lifetime-value class, marketing-response flag, or manually assigned customer segment is available. Instead, the goal is to discover customer groups that are internally coherent, quantitatively defensible, and interpretable for business decisions.

The study focuses on three practical questions. First, can the traditional RFM representation alone produce meaningful customer groups in this dataset? Second, do additional behavioral and return-related features improve the segmentation, or do they mostly restate information already captured by RFM? Third, do different clustering methods identify similar customer structures, or are the results highly method-dependent?

These questions are relevant because customer segmentation is useful only when the resulting groups can support different actions. A retailer might want to reactivate dormant customers, retain high-value repeat buyers, or convert recent light buyers into repeat customers. If the segmentation simply reflects noise, or if it changes completely when a different algorithm is used, it would be hard to justify such decisions. The task therefore combines data mining, model comparison, and business interpretation.

The final output of the project is a three-cluster customer segmentation based on RFM features and KMeans. The clusters are interpreted as **Dormant One-time Trialists**, **High-Value Loyal Customers**, and **Recent Casual Shoppers**. This segmentation is selected because it offers a strong balance of internal metric performance, stability relative to Ward hierarchical clustering, and clear business meaning.

The task is therefore not only technical. A technically valid clustering that cannot be named, explained, or acted upon would be weak for this project. Conversely, a business-friendly story that is not supported by metrics would also be weak. The report treats these two requirements together: the selected segmentation must be defensible numerically and useful enough to suggest different customer-management strategies.

The scope is limited to customer-level segmentation. The project does not attempt product recommendation, demand forecasting, fraud detection, or supervised churn prediction. It also does not claim that the identified segments are permanent customer types. Because RFM is snapshot-based, a customer can move between groups as new transactions arrive or as recency increases. The segments should therefore be understood as operational states at the end of the observation window, not as fixed psychological categories.

## 3. Methodological approach

The methodology has five main stages: cleaning, feature engineering, preprocessing, clustering, and interpretation.

The cleaning stage begins with the raw Excel workbook and produces a customer-attributable transaction table. Exact duplicate rows are removed, bad-debt adjustment rows are excluded, rows without customer IDs are dropped, and customers with no valid purchases are removed from the modeling universe. Cancellations and administrative stock codes are not ignored; instead, they are flagged so that they can be used consistently in later features. This design prevents monetary features from being inflated by administrative charges while still allowing return behavior to be studied.

The feature engineering stage converts line-item transactions into customer-level variables. Recency is measured as days between the snapshot date and a customer's last valid purchase. Frequency is the number of distinct valid-purchase invoices. Monetary value is the total valid purchase revenue attributed to the customer. Behavioral features measure order size, basket size, product variety, activity span, and purchase cadence. Return features measure cancellation volume and cancellation value relative to total customer activity. A validation table checks that the feature set contains **5,852 unique customers**, no null values, non-negative recency and tenure, positive monetary values, bounded return rates, and binary geography flags. All validation checks passed.

Several feature definitions are worth clarifying. `avg_order_value` is monetary value divided by frequency, so it measures average revenue per valid-purchase invoice. `avg_basket_size` is total purchased quantity divided by frequency. `unique_products` counts distinct valid product stock codes purchased by a customer. `active_months` counts the number of year-month periods in which the customer made at least one valid purchase. `tenure_days` is the time between the first and last valid purchase. For customers who purchased on only one calendar day, average interpurchase time cannot be calculated from consecutive purchase dates, so it is imputed with that customer's recency. This avoids introducing missing values while keeping one-off customers on a meaningful time scale.

The preprocessing stage standardizes the feature scales before clustering. Highly skewed positive variables such as frequency, monetary value, average order value, basket size, unique products, interpurchase time, cancellation count, and cancelled revenue are transformed with `log1p`, winsorized at the 1st and 99th percentiles, and standardized. `active_months` is log-transformed and standardized without winsorization. Variables such as recency, tenure, return rates, and `is_uk` are standardized directly. This policy reduces the influence of the extreme wholesale tail while preserving the fact that some customers are much larger than others.

The clustering stage compares three algorithms: KMeans, Ward hierarchical clustering, and Gaussian Mixture Models. KMeans uses k-means++ initialization, 10 restarts, and a fixed random seed of 42. Ward hierarchical clustering uses Euclidean distance and Ward linkage. Gaussian Mixture Models use full covariance matrices, k-means initialization, 5 restarts, and the same random seed. Each method is fitted on each of the three feature sets for cluster counts from **k = 2** to **k = 10**, producing **81** clustering runs in total.

The interpretation stage first evaluates each run with internal metrics, then compares partitions across methods and feature sets, and finally profiles the selected segmentation with the original customer-level variables. The final model is not chosen by a single metric alone. For example, Set A KMeans at k=2 has the highest KMeans silhouette score on Set A, but the selected Set A KMeans k=3 solution gives a better overall balance across Calinski-Harabasz, Davies-Bouldin, and interpretability. The k=3 solution is also more useful as a business segmentation because it separates recent low-frequency customers from truly dormant customers.

The method is intentionally conservative. It does not use customer names, descriptions, or any information that would be unavailable in a normal transactional database. It also avoids building a custom clustering objective for this one dataset. The goal is to test whether a standard, reproducible data-mining workflow can produce a useful segmentation before moving to more complex models.

Another methodological choice is to evaluate feature expansion cautiously. It would be easy to assume that Set C must be better because it contains the most information. In unsupervised clustering, however, extra dimensions can reduce separation when they are noisy, redundant, zero-inflated, or scaled in ways that dominate distance. This is why the project compares Sets A, B, and C empirically instead of treating the largest feature set as automatically superior.

## 4. Tools used

The project was implemented in Python with a reproducible script-based pipeline. The main libraries are **pandas** and **NumPy** for data manipulation, **openpyxl** for reading the Excel workbook, **scikit-learn** for preprocessing, KMeans, Gaussian Mixture Models, and internal clustering metrics, **SciPy** for Ward hierarchical clustering, **matplotlib** and **seaborn** for visualization, **UMAP** for two-dimensional visualization, and **pyarrow** for parquet storage.

The repository is organized around small scripts rather than one large notebook. Inspection, diagnostics, cleaning, exploratory analysis, feature construction, preprocessing, clustering, cross-method comparison, visualization, and cluster profiling are separated into different files under `scripts/`. Shared code for loading, cleaning, feature generation, preprocessing, clustering, and plotting is stored under `src/`.


The code also fixes the random seed at **42** for reproducibility. This matters especially for KMeans and GMM, which involve random initialization. Reproducibility does not make a clustering objectively correct, but it ensures that the reported metrics, labels, and cluster profiles can be regenerated from the same inputs. 

## 5. Metrics adopted

Because this is an unsupervised learning task, ordinary classification accuracy is not an appropriate metric. There is no ground-truth segment label against which predicted clusters can be compared. The evaluation therefore uses internal clustering metrics, agreement metrics, and business-facing profile measures.

The first internal metric is the **Silhouette score**, which measures how close each point is to its assigned cluster compared with the nearest alternative cluster. Higher values are better. The second is the **Calinski-Harabasz index**, which compares between-cluster dispersion with within-cluster dispersion. Higher values indicate more separated and compact clusters. The third is the **Davies-Bouldin index**, which measures average similarity between each cluster and its most similar neighboring cluster. Lower values are better.

These metrics are useful but not neutral. All three tend to reward compact, distance-separated clusters. That makes them especially suitable for KMeans and Ward clustering, whose objectives are closely related to Euclidean compactness. They are less favorable to Gaussian Mixture Models when the mixture components are elongated or overlapping, even if the density model itself fits the data. For that reason, the report treats GMM results carefully instead of simply calling them wrong.

The study also uses **Adjusted Rand Index (ARI)** and **Normalized Mutual Information (NMI)** to compare cluster assignments. ARI and NMI do not require a ground-truth label; they compare two partitions of the same customer set. In this project they are used in two ways. Cross-method agreement asks whether KMeans, Ward clustering, and GMM assign similar customers to clusters. Cross-set agreement asks whether adding behavioral or return features changes the segmentation structure.

Finally, the selected model is profiled with business measures: customer count, customer percentage, average recency, frequency, monetary value, product variety, active months, cancellation behavior, and revenue share. These profile measures do not replace clustering metrics, but they are necessary to decide whether the clusters are actually useful.

A final evaluation principle is that no metric is treated as absolute. Silhouette, Calinski-Harabasz, and Davies-Bouldin can disagree, especially when k changes. For that reason, the selected model is evaluated by the pattern of evidence rather than by a single maximum or minimum. This is important for the fact-checking of the report: the selected k=3 KMeans solution is the final choice because it is strong and interpretable, not because it wins every single metric in isolation.

This approach also avoids overstating what internal metrics can prove. Internal metrics can show that a partition is compact or separated under the chosen feature space, but they cannot prove that the clusters will improve marketing performance. That would require external validation using future purchase behavior or campaign outcomes. In this report, internal metrics are treated as evidence of structure, while the business profile is treated as evidence of usefulness.

## 6. Accuracy / quantitative measures


The customer-level feature table confirms that the segmentation task is nontrivial. Before clustering, the overall mean recency is **199.7 days**, but the median is **95 days**, showing that many customers purchased recently while a long tail has been inactive for much longer. The overall mean frequency is **6.26** orders, but the median is **3**. The overall mean monetary value is **GBP 2,916.75**, but the median is **GBP 856.02**. These differences between means and medians show why both transformation and robust interpretation are necessary.

**Table 1. Overall customer feature summary. Source: `outputs/tables/phase4_feature_stats.csv`.**

| Overall feature | Mean | Median | Comment |
|---|---:|---:|---|
| Recency | 199.7 days | 95 days | Long inactive tail |
| Frequency | 6.26 orders | 3 orders | Strong right skew |
| Monetary | GBP 2,916.75 | GBP 856.02 | Large wholesale-like tail |
| Unique products | 82.2 | 45 | Broad variation in catalog exposure |
| Active months | 4.36 | 3 | Many customers have short histories |

The feature validation also supports the reliability of the experiment. The final customer table has no missing values, every customer has at least one valid purchase, monetary value is strictly positive, return rates are bounded between 0 and 1, and `is_uk` is binary. This matters because clustering algorithms will always return labels, even when the input table contains hidden errors. The validation step reduces the risk that a cluster is caused by a feature construction mistake.

The strongest practical candidate is **Set A + KMeans + k=3**. Its internal metrics are a silhouette score of **0.4038**, a Calinski-Harabasz index of **6413.05**, and a Davies-Bouldin index of **0.8730**. This is not the maximum value for every metric in the entire grid: for example, Set A KMeans k=2 has a higher silhouette score of **0.4224**, and Set A Ward k=4 has a slightly lower Davies-Bouldin score of **0.8660**. However, the k=3 KMeans solution has the best overall balance for the project goal because it performs strongly on all three metrics and produces three interpretable customer groups rather than merging recent casual customers with either dormant or loyal customers.

The k=2 alternative is useful as a check. It mainly separates more active customers from less active customers, which is a legitimate broad structure. However, it is too coarse for the business question. A two-cluster segmentation would likely lead to one retention group and one non-retention group, but it would not distinguish customers who are low value because they are inactive from customers who are low value because they are still early in their relationship with the retailer. The k=3 model preserves that distinction while keeping the segmentation simple enough to explain.

The selected candidates by feature set and method show a clear pattern:

**Table 2. Selected clustering candidates by feature set and method. Source: `outputs/tables/phase6_selection_rationale.csv`.**

| Feature set | Method | Selected k | Silhouette | Calinski-Harabasz | Davies-Bouldin |
|---|---:|---:|---:|---:|---:|
| A: RFM | KMeans | 3 | 0.4038 | 6413.05 | 0.8730 |
| A: RFM | Ward hierarchical | 3 | 0.3704 | 5581.96 | 0.8952 |
| A: RFM | GMM | 2 | 0.3000 | 3025.18 | 1.2212 |
| B: RFM + behavior | KMeans | 2 | 0.3221 | 3675.09 | 1.1690 |
| B: RFM + behavior | Ward hierarchical | 2 | 0.2935 | 2792.89 | 1.0467 |
| B: RFM + behavior | GMM | 2 | 0.2497 | 2013.72 | 1.3486 |
| C: RFM + behavior + returns | KMeans | 2 | 0.2799 | 2425.30 | 1.3879 |
| C: RFM + behavior + returns | Ward hierarchical | 2 | 0.2878 | 2000.85 | 1.4322 |
| C: RFM + behavior + returns | GMM | 2 | 0.2309 | 1774.98 | 1.6618 |

![Figure 4. Silhouette scores across feature sets, methods, and k values.](../outputs/figures/06_curve_silhouette.png)

![Figure 5. KMeans elbow diagnostics support comparing compact low-k solutions rather than blindly increasing k.](../outputs/figures/06_kmeans_elbow.png)

The table supports two quantitative conclusions. First, the RFM feature set is consistently stronger than the expanded feature sets under compactness-oriented metrics. Adding behavioral variables lowers the selected KMeans silhouette from **0.4038** to **0.3221**, and adding return/geography variables lowers it further to **0.2799**. Second, KMeans and Ward hierarchical clustering are closer to each other than either is to GMM for the RFM solution. On Set A at k=3, KMeans and Ward have **ARI = 0.6101** and **NMI = 0.6385**. Their agreement rises to **ARI = 0.7118** and **NMI = 0.7316** at k=4. In contrast, Set A KMeans and GMM at k=3 have only **ARI = 0.3121** and **NMI = 0.3514**.

Cross-set agreement also suggests that behavioral features do not add a clearly stronger segmentation structure. For KMeans at k=2, Set A and Set B have **ARI = 0.7798** and **NMI = 0.6780**, meaning that Set B largely reproduces the broad RFM split. At k=3, the Set A versus Set B agreement falls to **ARI = 0.4863** and **NMI = 0.5006**, showing that the extra features do change some assignments but do not improve the internal metric profile. Set C is weaker still under the selected metrics, partly because return features are zero-inflated: **3,356 of 5,852 customers** have zero cancellation count and zero cancelled revenue.

The final cluster profile provides the most important business-facing quantitative result:

**Table 3. Final KMeans RFM k=3 cluster profile. Source: `outputs/tables/phase7b_cluster_profile_F1.csv`.**

| Final cluster | Customers | Customer share | Mean recency | Mean frequency | Mean monetary | Revenue share |
|---|---:|---:|---:|---:|---:|---:|
| Cluster 0: Dormant One-time Trialists | 1,820 | 31.1% | 471.0 days | 1.8 orders | GBP 538.75 | 5.7% |
| Cluster 1: High-Value Loyal Customers | 1,732 | 29.6% | 60.5 days | 15.5 orders | GBP 8,204.01 | 83.2% |
| Cluster 2: Recent Casual Shoppers | 2,300 | 39.3% | 89.9 days | 2.9 orders | GBP 816.93 | 11.0% |

![Figure 6. Final Set A KMeans k=3 segmentation shown with PCA and UMAP projections.](../outputs/figures/07_combined_F1_A_kmeans_k3.png)

The revenue concentration is strong. The **29.6%** of customers in Cluster 1 generate approximately **83.2%** of valid purchase revenue. Cluster 0 contains almost a third of customers but contributes only **5.7%** of revenue. Cluster 2 is the largest group by customer count and contributes **11.0%** of revenue. This structure is close to the common retail Pareto pattern, although the exact split here is based on the cleaned dataset and the chosen RFM clustering.

The median profile supports the same interpretation and reduces concern that the result is created only by extreme customers. Cluster 1 has median monetary value of **GBP 3,720.71**, compared with **GBP 324.48** for Cluster 0 and **GBP 692.54** for Cluster 2. Cluster 1 also has median frequency of **10** orders, while Cluster 0 has median frequency **1** and Cluster 2 has median frequency **3**. Even after using medians, the high-value cluster remains clearly distinct.

The final profile also shows that Cluster 1 is not simply a group of customers with unusually high average order value. Its average order value is higher than the other clusters, but the larger differences are in frequency, active months, tenure, and product variety. This means the group is best described as loyal and broad rather than merely high basket size. That distinction matters because it changes the recommended business action. The retailer should preserve the relationship and encourage continued exploration, not only push larger baskets.

![Figure 7. Cluster profile heatmap for the final segmentation.](../outputs/figures/07_f1_zscore_heatmap.png)

## 7. Experimental results obtained

The main experimental result is that a simple RFM representation is sufficient for the strongest and most interpretable segmentation in this dataset. Set A, which contains only recency, frequency, and monetary value, outperforms Sets B and C under the selected compactness metrics. This does not mean that behavioral variables are useless. They are useful for explaining what the clusters look like after the clusters are formed. However, they do not produce a cleaner partition than RFM in the main experiment.

The selected KMeans k=3 solution divides the customer base into three meaningful groups. **Cluster 0, Dormant One-time Trialists**, contains 1,820 customers. These customers have very high average recency, low order frequency, low product variety, and short active histories. Their mean recency is about 471 days, and their median frequency is only one order. They are best interpreted as customers who tried the retailer but did not develop a continuing relationship.

**Cluster 1, High-Value Loyal Customers**, contains 1,732 customers. It is smaller than Cluster 2 but commercially dominant. These customers have much lower recency, much higher frequency, and much higher monetary value than the other groups. Their mean frequency is 15.5 orders and their mean monetary value is GBP 8,204.01. They are active in an average of 9.6 months and have purchased an average of 178 unique products. Their high value comes mainly from repeated engagement and breadth rather than from one unusually large single order.

**Cluster 2, Recent Casual Shoppers**, contains 2,300 customers. These customers are relatively recent but not deeply engaged. Their mean recency is about 90 days, their mean frequency is 2.9 orders, and their mean monetary value is GBP 816.93. They are more promising than Cluster 0 because they have purchased recently, but they have not yet reached the loyalty and breadth of Cluster 1. This group likely mixes newer customers with light repeat buyers.

The distinction between Cluster 0 and Cluster 2 is one of the main reasons the project keeps the k=3 model. If the task only needed a high-value versus low-value split, k=2 would be defensible. However, from a retail management perspective, a customer who purchased recently but only a few times should not be treated the same as a customer who has been inactive for over a year. The two groups require different interventions, and the k=3 model makes that difference explicit.

The experiment also shows that returns are not a strong cluster-level separator in the current feature design. Return-rate variables differ only slightly across the three final clusters. The mean return rate by rows is 0.026 in Cluster 0, 0.030 in Cluster 1, and 0.022 in Cluster 2. The mean return rate by value is 0.023, 0.027, and 0.019 respectively. These differences are small compared with the differences in recency, frequency, active months, and product variety. Cluster 1 has more cancellations in absolute count, but that is largely because those customers conduct more business overall.

The cross-method results are mixed in a useful way. KMeans and Ward hierarchical clustering agree reasonably well on the RFM structure, especially at k=3 and k=4. This supports the claim that the main segmentation is not only an artifact of one algorithm. GMM diverges more strongly, especially as k increases, and its compactness metrics are weaker. The more careful interpretation is that GMM is modeling density in a different way, not that it simply fails. For an operational segmentation where each customer should be assigned to a clear action group, KMeans is the more suitable final choice.

Overall, the experiments answer the three project questions as follows. RFM alone can identify meaningful groups in the Online Retail II data. Adding behavioral and return features does not improve the main segmentation under the selected metrics, although those features enrich cluster profiling. KMeans and Ward clustering show substantial agreement on the RFM structure, while GMM is less aligned because its modeling objective is different.

The negative result for expanded feature sets is still informative. Set B and Set C were included because it is reasonable to suspect that product variety, basket size, activity span, and returns might reveal hidden customer types. The experiment shows that these variables do not improve the main partition on this dataset under the chosen preprocessing and metrics. This is a useful finding because it prevents overcomplicating the final segmentation.

The same result also helps explain how the project should be used. The final clusters should be assigned using the RFM model, while behavioral and return features should be used as profiling fields or secondary monitoring fields. For example, a customer can belong to the high-value loyal cluster and still have an unusually high return rate relative to other loyal customers. That return-risk signal is meaningful, but it should be layered on top of the segment rather than forcing a separate cluster.

## 8. Knowledge extracted

The first piece of knowledge extracted from the project is that customer value in this dataset is highly concentrated. A minority of customers account for the large majority of revenue. The high-value group is not defined only by large baskets; it is defined by recent activity, repeat purchasing, long tenure, many active months, and broad product engagement. This matters because the best business response is retention and relationship management rather than only basket-size upselling.

The second finding is that RFM remains a strong baseline for retail segmentation. More features do not automatically create a better customer partition. In this case, behavioral features such as active months and unique products are strongly related to frequency and monetary value. They help describe why loyal customers are valuable, but they do not replace the basic RFM structure. The lesson is methodological as well as commercial: a simple model with clear variables can outperform a larger feature set when the added variables are redundant or noisy.

The third finding concerns dormant customers. Cluster 0 represents customers who are old in recency and low in frequency. They should not be treated the same way as recent low-frequency customers. Their value contribution is small, so the appropriate action is low-cost reactivation or acquisition-channel diagnosis rather than expensive retention campaigns. If many dormant customers came from the same promotion or source, the retailer should investigate the acquisition process rather than assume that all dormant customers can be profitably won back.

The fourth finding concerns recent casual customers. Cluster 2 is not yet high value, but it is still reachable because the customers purchased more recently than Cluster 0. The business opportunity is to move some of them toward loyalty through second-purchase incentives, category recommendations, and early lifecycle communication. Without such engagement, many of them may eventually become dormant customers as their recency grows.

The fifth finding is that returns should be monitored at the customer level rather than treated as a separate cluster label in this dataset. Although **42.7%** of customers have at least one cancellation in the observation window, return behavior does not create a clear segment-level axis in the final clustering. A high-return-risk operational flag may still be useful, but it should be maintained alongside the segmentation rather than replacing the three-cluster structure.

Finally, the project shows the importance of matching the evaluation metric to the business deliverable. KMeans and Ward clustering are appropriate for producing compact and actionable customer groups. GMM may be useful for probabilistic density modeling, but its outputs are less aligned with the compact cluster definitions needed for this particular segmentation task. The same dataset can support different valid modeling questions, but the evaluation must match the intended use.

The practical knowledge can be summarized as three actions. For Cluster 0, the retailer should avoid expensive repeated outreach and instead test low-cost reactivation or examine acquisition sources. For Cluster 1, the priority is retention: service quality, early access, loyalty benefits, and monitoring of sudden behavioral change. For Cluster 2, the priority is conversion: recommendations, reminders, and offers designed to produce a second or third purchase before recency grows too large. These actions follow directly from the measured cluster profiles rather than from generic marketing labels.

A further lesson is that interpretability is not only a presentation issue. Because the selected features are familiar business concepts, the clusters can be discussed with non-technical stakeholders. A marketing manager can understand the difference between high recency and low frequency without needing to inspect a latent embedding. This makes the segmentation easier to operationalize and less fragile than a black-box representation that has slightly better numerical fit but no clear business vocabulary.

## 9. Directions for future research

Future work should first add external or temporal validation. The present project uses internal metrics and business interpretation, but it does not test whether cluster membership predicts future purchases, churn, or response to marketing. A stronger design would train the segmentation on an earlier time window and test whether the resulting clusters explain customer behavior in a held-out later window.

Second, the preprocessing choices should be tested through a sensitivity analysis. The current pipeline uses log transformation, 1st/99th percentile winsorization for several skewed variables, and standard scaling. These choices are reasonable for distance-based clustering, but they may influence cluster boundaries. A future experiment could vary winsorization thresholds, scaling policies, treatment of binary variables, and return-rate transformations, then compare the resulting ARI and metric changes.

Third, return behavior deserves a more detailed model. The Online Retail II data do not directly link a cancellation row to the original purchase row, so return rates are calculated at the customer level. If invoice-level return linkage were available, future work could distinguish product returns, partial cancellations, timing of returns, and repeated return patterns. A restricted analysis on customers with at least one cancellation could also test whether zero-inflation is masking a return-related structure.

Fourth, the static customer features could be expanded into temporal features. Rolling 90-day RFM values, purchase trajectory features, seasonality measures, and sequence models could distinguish customers who are newly acquired from customers whose engagement is declining. This is especially important for Cluster 2, which likely contains both new promising customers and stable light buyers.

Fifth, additional clustering methods could be explored. HDBSCAN, spectral clustering, and other density-aware methods may identify non-spherical groups or mark some customers as noise. These methods should be evaluated with metrics appropriate to their assumptions rather than only with compactness metrics.

Finally, the high-value loyal cluster could be sub-segmented. Cluster 1 contains only **29.6%** of customers but produces **83.2%** of valid purchase revenue. A second-stage analysis within this group could separate wholesale-like accounts, frequent small-basket loyalists, and broad catalog explorers. That finer segmentation would be commercially useful because the high-value group is where retention mistakes are most expensive.

Another practical extension would be to connect the segmentation to product categories. The current feature `unique_products` counts distinct stock codes, but it does not know whether products belong to the same theme, category, or season. Adding product taxonomy features could identify customers who repeatedly buy from a narrow category versus customers who explore the catalog broadly. This would improve recommendation strategies, especially for Cluster 2 and for sub-segments inside Cluster 1.

The final direction is deployment-oriented. A real retailer would need to rerun the segmentation periodically, monitor the monthly movement of customers between clusters, and define thresholds for intervention. For example, the number of customers moving from recent casual status toward dormant status could become a leading indicator for retention risk. Turning the analysis into such a monitoring system would move the project from one-time data mining toward an operational customer analytics workflow.

Cross-dataset replication would also strengthen the conclusion. Online Retail II is useful because it is public and detailed, but it represents one retailer, one product mix, and one time period. Running the same pipeline on another online retail dataset would show whether the dominance of RFM is a general pattern or a property of this particular business. If the same three-cluster structure appears repeatedly, the result would be more general. If not, the comparison would identify which market or data conditions make behavioral and return features more valuable.
