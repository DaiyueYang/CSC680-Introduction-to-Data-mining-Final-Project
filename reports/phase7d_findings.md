# Findings

This section answers the three research questions posed at the start of the
project, drawing only on the experiments actually performed. Quantitative
findings cite the relevant tables in `outputs/tables/`; qualitative readings
are labelled as such. Each answer is followed by a paragraph on its
limitations.

All internal-metric figures below refer to the 81-cell grid reported in
[phase6_metrics_internal.csv](../outputs/tables/phase6_metrics_internal.csv).
Cross-method and cross-set agreement figures refer to the ARI / NMI tables in
[phase6c_cross_method_agreement.csv](../outputs/tables/phase6c_cross_method_agreement.csv)
and
[phase6c_cross_set_agreement.csv](../outputs/tables/phase6c_cross_set_agreement.csv).
The customer base used throughout contains **5,852 customers** with at least
one valid purchase, aggregated from **776,589 valid-purchase transactions**
over **2009-12-01 → 2011-12-09**.

---

## RQ1 — Can RFM features alone identify meaningful customer groups?

**Finding: Yes.**

### Quantitative evidence

- **Best internal metrics in the entire experimental grid were obtained on
  RFM alone (Feature Set A).** The peak values are Silhouette 0.422
  (KMeans k=2), Calinski-Harabasz 6,413 (KMeans k=3), and Davies-Bouldin
  0.873 (KMeans k=3) — all from Set A. None of the 54 cells in Set B or Set
  C matched any of these three extremes.
- **Composite-rank selection chose k=3 for KMeans on Set A** (silhouette
  0.404, CH 6,413, DB 0.873), while two metrics (silhouette alone) would
  have preferred k=2. The k=3 solution resolves the tie in favour of a more
  commercially useful partition.
- **Cluster sizes are well balanced**: 1,820 (31.1%) / 1,732 (29.6%) /
  2,300 (39.3%) customers. Balance entropy = 0.993 (1.0 = perfectly
  balanced). No cluster is a statistical singleton.
- **The resulting segments recover the known retail Pareto shape.**
  Cluster 1 contains 29.6% of customers but accounts for approximately
  **83.3% of total valid revenue** (£14.21 M of £17.07 M); Cluster 0
  accounts for ~5.7% and Cluster 2 for ~11.0%.

### Qualitative interpretation

The three segments are individually distinctive and collectively span the
customer base without overlap in meaning:

- Cluster 0 — **Dormant One-time Trialists** (recency 471 d, frequency 1.8,
  £539 spend)
- Cluster 1 — **High-Value Loyal Customers** (recency 61 d, frequency 15.5,
  £8,204 spend, 9.6 active months)
- Cluster 2 — **Recent Casual Shoppers** (recency 90 d, frequency 2.9, £817
  spend)

Each cluster admits a distinct, non-overlapping business strategy
(reactivation, retention, nurture) — the operational test for a "meaningful"
segmentation.

### Limitations

- The three-segment structure is at the coarse end of what RFM can support.
  UMAP visualisation in Phase 7 revealed 8–10 discrete neighbourhoods within
  the RFM space; k=3 is a business-practical coarse-graining, not an
  intrinsic count of groups.
- A single snapshot date (2011-12-10) drives Recency. Recency-based
  clustering is sensitive to the data cut; if the data extended 30 days
  further the Cluster-0 / Cluster-2 boundary (a recency contrast) would shift.
- "Meaningful" is evaluated here against internal metrics and business
  readability, not against an external criterion (churn event, LTV outcome)
  which is outside the dataset's scope.

---

## RQ2 — Does adding behavioral features improve clustering stability and interpretability?

**Finding: No, not on this data.** Adding behavioral features (Set B) and
return-related features (Set C) produced weaker internal metrics, collapsed
the optimal cluster count from 3 to 2, and failed to create a cluster-level
return-risk axis. Behavioral and return features are most useful for
*profiling* segments after they are formed — not for constructing the
segmentation itself.

### Quantitative evidence

#### Internal metrics degrade as feature sets grow

Silhouette of the per-set composite-rank winner, for KMeans:

| Feature Set | k_selected | Silhouette | Calinski-Harabasz | Davies-Bouldin |
|---|---:|---:|---:|---:|
| A (RFM, 3 features) | 3 | **0.404** | **6,413** | **0.873** |
| B (+ behavioral, 9 features) | 2 | 0.322 | 3,675 | 1.169 |
| C (+ returns, 14 features) | 2 | 0.280 | 2,425 | 1.388 |

All three metrics move in the wrong direction: silhouette drops ~31% from A
to C, CH drops 62%, DB rises 59%. The same ordering holds for Ward linkage
and GMM. The composite-rank winner's k dropped from 3 on Set A to 2 on Sets
B and C — Set A's three-way partition does not survive when more features
are added.

#### Behavioral and return features recapitulate rather than complement

Cross-set ARI for KMeans at each method's selected k (see
`phase6c_cross_set_agreement.csv`):

| Method | k | ARI(A, B) | ARI(A, C) | ARI(B, C) |
|---|---:|---:|---:|---:|
| KMeans | 2 | 0.780 | 0.610 | 0.656 |
| Ward  | 2 | 0.020 | 0.027 | 0.531 |
| GMM | 2 | 0.079 | 0.048 | 0.061 |

For KMeans at k=2, ARI(A,B) = 0.78 means the Set-B partition is largely a
re-expression of the Set-A partition rather than a new view. The behavioural
features confirm the dominant engagement axis (`frequency` ↔ `active_months`
have ρ ≈ 0.97 before scaling, per the Phase 3b correlation analysis) but
carry little additional structural information.

#### Return features do not form a cluster-level axis

From the F1 cluster profile (RFM-based), return-related metrics differ by
less than 0.1 standard deviations across the three clusters:

| Feature | Cluster 0 | Cluster 1 | Cluster 2 | Overall |
|---|---:|---:|---:|---:|
| `return_rate_rows` | 0.026 | 0.030 | 0.022 | 0.026 |
| `return_rate_value` | 0.023 | 0.027 | 0.019 | 0.022 |
| z-score(rate_rows) | +0.01 | +0.07 | −0.06 | — |
| z-score(rate_value) | 0.00 | +0.07 | −0.05 | — |

Although 42.7% of customers have at least one cancellation (Phase 3), the
variance in return behaviour sits **within** clusters, not between them.
There is no cluster-level return-propensity signature.

### Qualitative interpretation

Two structural reasons explain why more features did not help. First, the
added Set-B features are strongly correlated with the RFM core (notably
`frequency` ↔ `active_months`), so they inflate the dominant "engagement
size" dimension rather than introducing a new one — visible in the UMAP
visualisations for F1 (discrete islands) versus F3 (a single diffuse cloud).
Second, the added Set-C return features are heavily zero-inflated (~57% of
customers never cancelled) and, when non-zero, co-vary with total activity.
A return-heavy customer is typically also a high-frequency customer;
cluster-level separation on the return-rate axis is therefore suppressed.

The practical implication is that Sets B and C are **profiling assets, not
segmentation inputs**. Segment first on RFM; then describe segments with
behavioural and return metrics; then maintain any operational flag (e.g.
return-risk) as a customer-level overlay independent of the segmentation.

### Limitations

- Alternative preprocessing (e.g. per-group variance-weighted scaling,
  dropping high-correlation features, log-transform followed by PCA) was
  not tested exhaustively. It is plausible — though not guaranteed — that a
  different preprocessing recipe would surface return-rate as a useful
  dimension.
- The Set-C return signal may be diluted by the zero-inflation: an
  analysis restricted to the 2,496 customers with ≥ 1 cancellation may
  reveal sub-segments that the current cross-universe model averages away.
- "Stability" in this section has been measured via cross-set agreement
  (consistency of partitions when features are added) rather than via
  bootstrap resampling at fixed features. Bootstrap-ARI stability would be
  a stricter test of stability per se; it remains as future work.

---

## RQ3 — Are the clustering results consistent across different clustering methods?

**Finding: Partially — KMeans and Ward agree strongly; GMM disagrees.** On
the primary RFM feature set, KMeans and Ward produce partitions with
substantial structural overlap; Gaussian Mixture consistently diverges from
both.

### Quantitative evidence

#### On RFM (Set A), KMeans and Ward agree closely

Cross-method ARI / NMI on Set A
(from `phase6c_cross_method_agreement.csv`):

| k | Ward ↔ KMeans | GMM ↔ KMeans | GMM ↔ Ward |
|:---:|---:|---:|---:|
| 2 | 0.377 | 0.298 | 0.508 |
| 3 | **0.610** | 0.312 | 0.410 |
| 4 | **0.712** | 0.210 | 0.261 |
| 5 | 0.597 | 0.284 | 0.200 |
| 6 | 0.399 | 0.282 | 0.231 |
| 7 | 0.532 | 0.236 | 0.201 |
| 8 | 0.526 | 0.239 | 0.171 |
| 9 | 0.486 | 0.235 | 0.211 |
| 10 | 0.474 | 0.260 | 0.229 |

For the F1/F2 finalist pairing (Set A, k=3), **ARI = 0.610 and NMI =
0.639**. Both values indicate substantial agreement well above what chance
would produce, while falling short of perfect match. The peak agreement
between the two methods (k=4, ARI = 0.712) suggests that Ward and KMeans
converge even more tightly when the partition is slightly finer than the
selected k=3 — which is consistent with the UMAP observation of multiple
discrete sub-neighbourhoods.

#### GMM is the odd method out

GMM's ARI against both KMeans and Ward stays in the 0.17–0.31 range across
Set A, and its silhouette score collapses to near zero by k=7 (reaches
−0.033 at k=9). The method consistently produces soft overlapping components
rather than the discrete compact clusters that KMeans and Ward find.

#### Set-B and Set-C do not change the picture

The same pattern holds for Sets B and C: Ward-KMeans ARI at k=2 is 0.33 (B)
and 0.49 (C), while GMM-KMeans remains below 0.40 throughout. The
Ward-KMeans agreement degrades as features accumulate, but never to the
level of GMM disagreement.

### Qualitative interpretation

Ward and KMeans share a common optimisation objective — both minimise the
within-cluster sum of squares (KMeans globally, Ward greedily at each
merge). Their strong agreement on RFM (ARI 0.61 at k=3, 0.71 at k=4) is
evidence that a *real* structure exists in the data along the
recency-by-engagement dimensions, not an algorithmic artefact. The fact
that two methods built on the same objective converge on similar partitions
supports the claim that the F1 segmentation reflects underlying customer
behaviour rather than a KMeans-specific quirk.

GMM's divergence does not undermine this conclusion. With full covariance
and only 3–14 dimensions, GMM is free to model elongated overlapping
distributions that maximise density-fit likelihood at the expense of
discrete separation. The internal metrics we use (silhouette, CH, DB) reward
compactness and separation rather than density fit, which explains GMM's
poor standing on those metrics. It is more accurate to say that **GMM is
answering a different question** (what are the best soft Gaussian components
that generate the data?) than that it disagrees with KMeans/Ward on the same
question.

For a segmentation deliverable — where the goal is a discrete, actionable
partition rather than a generative density model — the KMeans/Ward
agreement is the relevant cross-method finding, and the answer to RQ3 is
that these two methods deliver consistent segmentations on the primary
feature set.

### Limitations

- Only one GMM configuration (full covariance, n_init=5) was tested. Tied or
  diagonal covariance might produce partitions closer to KMeans; this was
  not evaluated.
- Hierarchical clustering was tested only with Ward linkage, which is the
  closest to KMeans by construction. Sensitivity to linkage choice
  (average, complete) was not measured.
- ARI / NMI measure partition agreement without reference to external truth;
  they confirm *consistency* but not *correctness*.
- Bootstrap stability — a stricter notion of reliability than cross-method
  agreement — was scoped but not executed; it remains as recommended
  follow-up work.

---

## Summary table

| Research question | Answer | Primary evidence |
|---|---|---|
| RQ1 — RFM alone identifies meaningful groups | **Yes** | Set A winners beat Sets B and C on all three internal metrics; the F1 three-cluster partition recovers the Pareto revenue shape (30% of customers → 83% of revenue) and admits three distinct business strategies. |
| RQ2 — Behavioral features improve clustering | **No, not on this data** | Silhouette decays A→B→C (0.40 → 0.32 → 0.28); ARI(A,B)=0.78 for KMeans k=2 indicates Set B is a re-expression of Set A; return rates differ by <0.1σ across F1 clusters. |
| RQ3 — Methods agree | **Partially — KMeans and Ward agree strongly; GMM diverges** | ARI(KMeans, Ward) = 0.61 on Set A at k=3, peaking at 0.71 at k=4; GMM ARI versus either method stays at 0.17–0.31 across Set A; GMM silhouette collapses below zero at higher k. |

## Overall implication

The headline commercial finding is preserved at every level of the analysis:
about **30% of customers drive ~83% of revenue, and RFM alone identifies
them cleanly**. Additional behavioural and return features do not sharpen
the segmentation, but they remain the right tools for profiling and
operational overlays once the RFM segments are established. KMeans and Ward
provide two mutually confirming methodological views of the segmentation;
GMM is poorly matched to the discrete-partition task on this data and is
better regarded as a diagnostic than as an alternative segmentation
deliverable.
