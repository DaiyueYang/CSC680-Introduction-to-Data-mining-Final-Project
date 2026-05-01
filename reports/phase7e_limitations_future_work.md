# Limitations and Future Research Directions

The results presented in this project are grounded in a single public
dataset, a single snapshot window, a specific preprocessing recipe, and a
small set of clustering algorithms with fixed hyper-parameters. Each of
these choices is defensible but also narrows the generality of the
conclusions. This section lists the limitations we regard as most material
to the interpretation of the findings, and then sketches realistic
extensions that would address them.

## 6.1 Limitations

### 6.1.1 Limitations of internal clustering metrics

The three metrics used for model selection — Silhouette (Euclidean),
Calinski-Harabasz, and Davies-Bouldin — all reward **compactness and
clean separation** of clusters in the scaled feature space. They implicitly
assume that "good" clusters are convex, spherical, and approximately
equi-sized. On this project, the tendency of all three metrics to favour
**k = 2** on Sets B and C, and the composite disagreement within Set A
(Silhouette peaking at k = 2, CH and DB at k = 3), are direct manifestations
of this bias rather than evidence about the true group structure.

The bias also explains why **GMM underperformed across the grid**. With
full covariance, GMM legitimately models elongated, overlapping components
whose density fit is high but whose silhouette is low. Reporting GMM as
"inferior" on the basis of silhouette alone would be a misreading: GMM is
not worse at the same task — it is answering a different question
(generative density estimation). An evaluation protocol that included
likelihood-based measures such as BIC / AIC alongside the compactness
metrics would give a more balanced cross-method comparison. We recorded BIC
and AIC in `phase6_gmm_diagnostics.csv` but did not promote them into the
composite-rank selection.

Finally, internal metrics cannot detect **over-parsimony**. The fact that
UMAP visualisation of Set A revealed 8–10 discrete neighbourhoods, while
the composite rank selected k = 3, indicates that the chosen partition is
a coarse-graining rather than a full description of the data's structure.
Internal metrics tolerated this because collapsing smaller clusters into
larger ones improves both compactness and separation.

### 6.1.2 Sensitivity to preprocessing choices

The preprocessing pipeline in Phase 5 applies `log1p` to heavy-tail
variables, winsorizes the 1st and 99th percentiles of those variables, and
standardizes the full matrix. These choices are reasonable but are not
neutral:

- The **winsorization thresholds (1% / 99%)** were selected as a balance
  between preserving the wholesale-customer tail and limiting its distance
  contribution in KMeans. A 5% / 95% cap would have folded that tail into
  the mainstream; a 0.1% / 99.9% cap would have left it essentially
  untouched. We did not quantify sensitivity to this parameter.
- The decision to **leave `return_rate_rows` and `return_rate_value`
  unwinsorized** pushed their maximum z-scores above 10. This amplified
  the contribution of a small number of return-heavy customers to the
  Euclidean distance in KMeans clustering on Set C, and may have
  depressed silhouette on that set. A sensitivity analysis with mild
  winsorization on the rate features is a straightforward follow-up.
- `StandardScaler` was applied uniformly to all features, including the
  binary `is_uk`. This produces asymmetric z-scores (non-UK → −3.2, UK →
  +0.3) that mechanically inflate the 9% non-UK minority's distance
  contribution. Running the pipeline with `is_uk` passed through raw or
  dropped entirely would test whether this feature contributed or harmed
  the clustering.
- Log-transforming `active_months` was treated as borderline. Running with
  and without the transform would measure how much the Set-B silhouette
  depends on this single choice.

In short, the preprocessing recipe has roughly a dozen tunable decisions,
each small individually. A formal sensitivity study — repeat the whole
pipeline with each decision reversed, and report the spread of the final
Silhouette / CH / DB — would be an honest complement to the point estimates
reported here.

### 6.1.3 Possible issues with return handling

Return and cancellation information was encoded as **customer-level
aggregates** (`cancel_count`, `cancelled_revenue`, `return_rate_rows`,
`return_rate_value`) built from the subset of rows with invoice prefix
`C`. This is the simplest defensible approach but it omits at least three
structural features of returns:

1. **No transaction-level linkage between a cancellation and its original
   purchase.** The dataset does not store a "cancels invoice X" field, so
   we cannot match returns to their corresponding sales. As a result,
   return-rate features are computed against the customer's full purchase
   volume rather than against the specific sales that were later returned.
   A customer who returned one of a small number of recent purchases looks
   identical, in our features, to a customer who returned a similar share
   of many historical purchases.
2. **Zero-inflation dominated the feature distribution.** Approximately
   57% of customers never cancelled, so all four return-related features
   have a large zero mass and a comparatively small non-zero tail. This
   zero-inflation undermines the standardization step (`StandardScaler`
   centers on a mean near zero and the non-zero tail appears as a long
   right-tail rather than as a distinct mode). A two-part model — a
   binary "ever cancelled" flag combined with a continuous severity
   feature conditional on having cancelled — would give the return signal
   a cleaner representation.
3. **Return timing was not modelled.** A cancellation on day 3 of an
   invoice is operationally different from a cancellation on day 30.
   Without the linkage to the originating invoice we cannot extract
   time-to-return, which is a well-known signal of dissatisfaction vs.
   opportunism. This is a data-level rather than a method-level limitation.

Consequently, our finding that return features do not drive cluster-level
separation should be read as "return features *as we represented them*
do not drive segmentation" — a weaker claim than "returns do not matter."

### 6.1.4 Time-window dependence

All analysis sits on a snapshot date of **2011-12-10**, chosen as `max
(invoice_date) + 1 day`. Two consequences follow:

- **Recency-based clustering is sensitive to the cut.** Shifting the
  snapshot forward by a month would push customers who bought in late
  November from Cluster 1 toward Cluster 2 and from Cluster 2 toward
  Cluster 0. Because Recency was the single most distinctive feature in
  the F1 profile (z = +1.30 for Cluster 0, −0.67 for Cluster 1), the
  absolute cluster boundaries will move with the cut-date.
- **The dataset terminates in mid-holiday season.** The December 2011
  values in monthly summaries are artefactually low because the data
  ends 2011-12-09. We flagged this in Phase 3 EDA but did not rebalance
  for it. A fair robustness check would re-run the whole pipeline on
  data truncated at, for instance, 2011-11-30 to exclude the partial
  month.
- **The two-year window is short for lifecycle modelling.** Several
  features we define — tenure, active months, interpurchase interval —
  are right-censored by the window itself. A customer who first appeared
  in 2009-12 and continued purchasing into 2011-12 appears as
  "long-tenured" in our features, but we have no way to distinguish a
  genuine long-term loyalist from a customer who happened to start early
  and would have churned anyway. Longer histories would disambiguate
  these cases.

### 6.1.5 Lack of external ground truth labels

Unsupervised evaluation was the only option available to us — the
dataset does not contain a customer-level outcome variable (churn flag,
LTV class, marketing-segment tag) against which cluster quality could be
validated externally. Consequences:

- The composite-rank selection is justified within the project but not
  anchored to any downstream business outcome. "Best cluster" was
  operationalised as "lowest composite of Silhouette / CH / DB." A
  different operational target — say, highest customer-count retention
  at 6 months conditional on cluster — could select a different k or
  method.
- The cluster narratives in §5 are plausible and internally consistent,
  but plausibility is not validation. A Cluster 1 customer "looks like a
  loyal wholesale account," but whether that cluster membership
  *predicts* wholesale-like future behaviour has not been tested.
- Without external validation, conclusions are necessarily about the
  structure of the customer-level feature space, not about the true
  customer segments that drive the business.

This is a limitation of the evaluation regime, not of the pipeline. A
held-out-window validation design (§6.2.3) would address it directly.

### 6.1.6 Richness of customer behaviour modelling

The customer-level representation used here is an **aggregation** of
transaction histories. Aggregation discards most of the temporal, relational,
and taxonomic structure that could inform segmentation:

- **Order sequences are collapsed to means.** A customer who bought
  £100/month for 10 months looks identical, in our features, to one who
  bought £1,000 once. The `avg_interpurchase_days` feature is an average,
  not a pattern; bimodal or bursty customers are indistinguishable from
  uniform ones.
- **Product hierarchy is ignored.** Customers are characterised by
  `unique_products` and `avg_basket_size`, but not by the **categories**
  they purchase, the price-tier distribution of their baskets, or
  co-purchase patterns. Two customers with the same `unique_products`
  count but entirely disjoint product sets are treated as equivalent.
- **Geography is reduced to a binary.** `is_uk` captures one axis of a
  potentially richer country-level signal (41 distinct countries in the
  raw data), but the skew made finer geographic encoding low-signal.
  Ignoring it is defensible here but loses any cross-national segmentation
  opportunity.

Richer representations — sequence embeddings, category-vector features,
graph structures — are the natural next step (see §6.2).

## 6.2 Future research directions

### 6.2.1 Temporal sequence features

The clearest methodological extension is to represent each customer as a
**sequence** of transactions rather than a vector of aggregates. Three
concrete approaches, in increasing complexity:

- **Rolling RFM.** Compute RFM features in sliding windows (e.g., 90-day
  steps) and describe each customer by the *trajectory* of their RFM
  vector across the two-year span. Simple cluster-of-trajectories
  methods (e.g., k-Shape, DTW-KMeans) would then reveal dynamic patterns
  invisible in the current static view — rising, falling, bursty,
  steady.
- **Inter-purchase-interval sequence modelling.** Model each customer's
  sequence of invoice timestamps as a point process. Features from a
  Hawkes or Poisson-process fit (baseline intensity, self-excitation)
  would add rhythm information that our single-number averages erase.
- **Sequence embeddings.** Train a small transformer or recurrent
  autoencoder on (customer, date, stock_code, quantity) tuples and
  cluster the resulting customer embeddings. This would learn a
  representation that compresses both *what* and *when* a customer buys.

Any of these extensions directly addresses §6.1.6 (richer modelling) and
§6.1.4 (temporal structure).

### 6.2.2 Density-based and nonlinear clustering

The UMAP visualisation of Set A in Phase 7 revealed 8–10 compact,
non-convex neighbourhoods — a structure that KMeans and Ward gloss over
because both methods assume convex clusters. Density-based methods are a
natural next step:

- **HDBSCAN** on the scaled matrix would identify dense neighbourhoods as
  clusters while assigning isolated customers to a "noise" label — a
  direct acknowledgement that some customers are not meaningfully
  cluster-members.
- **DBSCAN with carefully tuned `eps`** on the UMAP-embedded coordinates
  would cluster in a nonlinear space that already reflects neighbourhood
  structure.
- **Spectral clustering** would provide a third method with different
  assumptions (graph-Laplacian eigenstructure) and give a more rigorous
  cross-method agreement test than KMeans / Ward / GMM alone.

Comparing the number of density-based clusters against the k = 3
composite choice would quantify **how much the parsimonious segmentation
over-aggregates**, answering §6.1.1's concern about internal-metric bias
toward few clusters.

### 6.2.3 Validating segments against downstream business outcomes

The most principled fix for §6.1.5 is to introduce an external outcome
and validate segments against it. Two concrete designs are feasible on
this dataset:

- **Held-out-window churn validation.** Re-run the pipeline on
  transactions through 2011-09-09, compute cluster assignments on that
  reduced universe, and check whether cluster membership predicts
  whether each customer is *active* in the subsequent 90-day window
  (2011-09-09 → 2011-12-09). A useful segmentation should yield clearly
  different activity rates across clusters; Cluster 0 would be expected
  to remain dormant, Cluster 1 to remain active. Predictive lift above
  simple RFM-quartile baselines would quantify the segmentation's
  incremental value.
- **Revenue-share validation at quarter granularity.** For each cluster
  and each calendar quarter, compute share of total revenue. A stable
  segmentation should preserve Cluster 1's ≈83% revenue share across
  quarters; large quarter-to-quarter drift would indicate that clusters
  conflate structurally-different customer types.

Beyond this dataset, a proper **A/B test of strategies** per cluster
(reactivation campaign on Cluster 0, retention program on Cluster 1)
would give causal rather than correlational validation — but requires a
live retail partner and is outside the scope of an academic project.

### 6.2.4 Generalisation to other retail datasets

Online Retail II is a specific retailer with specific characteristics
(UK-based, wholesale-tilted, seasonal gifting product mix, two-year
window). Whether the findings of this project generalise is an empirical
question that the current dataset alone cannot answer. Two realistic
follow-ups:

- **Cross-dataset replication.** Apply the full pipeline to UCI Online
  Retail I (a subset of this dataset covering 2010-12 to 2011-12) to
  measure whether clusters are consistent across overlapping windows;
  then to Instacart or Kaggle-style e-commerce datasets with different
  product mixes. Consistency of the 3-cluster RFM shape would argue for
  robustness; divergence would localise the finding to the retailer.
- **Multi-retailer meta-analysis.** Build Set-A / B / C features across
  several retail datasets, run the same clustering grid on each, and
  compare cluster shapes and revenue concentration. A meta-analytical
  claim about "how many customer segments exist in retail data" would
  require this kind of replication.

### 6.2.5 Smaller but useful follow-ups

A number of low-cost extensions would strengthen the current study without
re-scoping it:

- **Bootstrap ARI at the selected k** for each finalist (50–100
  resamples) to report stability as a mean + std figure, completing the
  stability dimension of the original experimental plan (RQ2 phrasing).
- **Restricted Set-C analysis** on the 2,496 customers with ≥1
  cancellation, to test the §6.1.3 hypothesis that zero-inflation is
  what suppressed the return signal in the main run.
- **Sensitivity sweep on the preprocessing recipe** (winsorization
  thresholds, `active_months` log transform, `is_uk` handling) with
  the composite-rank score reported for each variant — see §6.1.2.
- **Sub-segmentation of Cluster 1** at k = 4 or k = 5 on the
  Cluster-1-only subset, to separate wholesalers from heavy-retail
  loyalists — a question raised by §5 but not answered.

## 6.3 Closing note

The findings reported in this project are strongest where they are most
closely tied to the RFM framework, the UK-dominated Online Retail II
dataset, and the two-year 2009–2011 window. Where the project touches
richer temporal or behavioural questions, the limitations above should be
read as constraints on scope rather than as negative evidence: return
behaviour, cadence, and product affinity are plausibly important segmentation
drivers that this pipeline simply did not represent in enough depth to
surface. Each of the future directions in §6.2 is designed to test one of
those hypotheses on firmer ground.
