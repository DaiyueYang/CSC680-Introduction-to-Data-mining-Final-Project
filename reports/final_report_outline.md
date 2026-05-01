# Final Report Outline

Customer Segmentation in Online Retail II Using RFM and Behavioral Features.

This outline is written to be implementable — every reference points to a
specific artifact already produced by the pipeline (in
`outputs/tables/`, `outputs/figures/`, `reports/`, or `data/processed/`).
Suggested section lengths assume a 25–30 page report (~7,500 words) and
can be compressed or expanded as needed.

## 0. Front matter
- Title page: project title, course code, student name/ID, date.
- Abstract (150–200 words): problem, approach, headline finding
  ("30% of customers drive ~83% of revenue; RFM alone identifies them
  cleanly; behavioural and return features profile but do not segment").
- Table of contents, list of figures, list of tables.

---

## 1. Introduction (≈ 400–600 words)

**Purpose.** Frame the problem, state the three research questions, preview
the contribution.

**Key points.**
- Why customer segmentation matters in retail (targeting, retention,
  resource allocation).
- Why this specific dataset (public UCI Online Retail II, two years of
  transactional data — well suited to RFM + behavioural features).
- The three research questions verbatim:
  - RQ1. Can RFM features alone identify meaningful customer groups?
  - RQ2. Does adding behavioural features improve clustering stability
    and interpretability?
  - RQ3. Are the clustering results consistent across different clustering
    methods?
- A one-paragraph preview of the finding so the reader knows the arc
  before reading the evidence.
- A one-paragraph roadmap of the report.

**Figures / tables to insert.** None strictly required; an optional
high-level pipeline block-diagram (section ordering → artifact flow) can be
placed here if desired.

---

## 2. Dataset description (≈ 400–500 words)

**Purpose.** Describe the source, structure, and scale of the data the
analysis is built on.

**Key points.**
- Source: UCI Machine Learning Repository, Online Retail II.
- Two sheets: `Year 2009-2010` and `Year 2010-2011`; total raw rows
  1,067,371; date range 2009-12-01 → 2011-12-09.
- Eight source columns with the exact names used by the dataset
  (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`,
  `Price`, `Customer ID`, `Country`). Flag column-name differences from
  Online Retail I (no `InvoiceNo`, no `UnitPrice`, space in "Customer ID").
- Row granularity: one row per invoice line item, not one row per
  transaction.
- UK-dominated (~91% of rows).

**Tables.**
- **T2.1 Dataset summary** — rows, sheets, date range, unique customers
  (raw), unique invoices, unique products, countries. Sourced from
  [outputs/tables/phase1_inspection.txt](../outputs/tables/phase1_inspection.txt).
- **T2.2 Column dictionary** — column name, dtype, description. Include
  the "naming note" row: `Customer ID` has a space; `Invoice`/`Price` not
  `InvoiceNo`/`UnitPrice`.

**Figures.** None required.

---

## 3. Data exploration (≈ 800–1,000 words)

**Purpose.** Show distributional properties, quality issues, temporal
behaviour, and return patterns before cleaning decisions are made.

**Key points.**
- Transaction-level distributions: Quantity, Price, Line Revenue — all
  strongly right-skewed; skew ≈ 401 for Quantity, 33 for Price, 593 for
  Line Revenue. Log-transform will be needed at the customer level.
- Monthly volume, invoice counts, and revenue show a **clear Oct–Nov
  holiday spike** in both years (Nov 2010: 58.7k lines / £1.16M / 1,606
  active customers; Nov 2011: 62.9k / £1.14M / 1,660). Dec 2011 is
  artefactually low because the data ends 2011-12-09.
- **Saturday is effectively closed** — ~400 rows total on Saturdays vs
  150k–200k on other weekdays.
- **Returns / cancellations**: 18,220 cancellation rows (2.29% by row,
  **5.63% by absolute value**); 42.7% of customers have at least one
  cancellation. Returns skew toward higher-ticket items.
- **Data-quality headlines (to be resolved in §4):** 22.77% of rows miss
  `Customer ID`; 1.14% are exact duplicates; another 2.1% more duplicates
  come from the 2010-12 sheet overlap; 1.8% invoice-prefix-`C`
  cancellations; 6 `A`-prefix admin rows; 13 admin `StockCode`s to
  blacklist (`POST`, `DOT`, `M`, etc.).
- **Customer-level preliminary EDA**: 5,942 non-null-Customer-ID accounts
  (later refined to 5,852 after cleaning); heavy right skew on every
  count/money variable at customer level (skew 12 for frequency, 25 for
  monetary); bimodal `recency_days` (one mass near 0, one near 738);
  strong multicollinearity (`frequency` ↔ `active_months` ρ ≈ 0.97 on
  log1p).

**Tables.**
- **T3.1 Per-variable describe + skew + kurtosis** —
  [outputs/tables/phase3_eda_describe.csv](../outputs/tables/phase3_eda_describe.csv).
- **T3.2 Data quality diagnostics** — 17-row summary of issue counts —
  [outputs/tables/phase1_diagnostics.csv](../outputs/tables/phase1_diagnostics.csv).
- **T3.3 Customer-level summary stats** (skew + Tukey upper-outlier %) —
  [outputs/tables/phase3_customer_summary_stats.csv](../outputs/tables/phase3_customer_summary_stats.csv).
- **T3.4 Monthly activity table** —
  [outputs/tables/phase3_monthly_activity.csv](../outputs/tables/phase3_monthly_activity.csv).

**Figures.**
- **F3.1 Quantity distribution (linear + log1p)** —
  [outputs/figures/03_eda_dist_quantity.png](../outputs/figures/03_eda_dist_quantity.png).
- **F3.2 Unit-price distribution (linear + log1p)** —
  [outputs/figures/03_eda_dist_price.png](../outputs/figures/03_eda_dist_price.png).
- **F3.3 Line-revenue distribution (linear + log1p)** —
  [outputs/figures/03_eda_dist_line_revenue.png](../outputs/figures/03_eda_dist_line_revenue.png).
- **F3.4 Monthly invoices / revenue / active customers** —
  [outputs/figures/03_eda_time_monthly.png](../outputs/figures/03_eda_time_monthly.png).
- **F3.5 Weekday × hour heatmap** —
  [outputs/figures/03_eda_time_weekday_hour_heatmap.png](../outputs/figures/03_eda_time_weekday_hour_heatmap.png).
- **F3.6 Monthly cancellation count** —
  [outputs/figures/03_eda_returns_monthly_count.png](../outputs/figures/03_eda_returns_monthly_count.png).
- **F3.7 Customer-level histograms (6-panel grid)** —
  [outputs/figures/03_eda_customer_histograms.png](../outputs/figures/03_eda_customer_histograms.png).
- **F3.8 Customer-level correlation heatmap (log1p)** —
  [outputs/figures/03_eda_customer_correlation.png](../outputs/figures/03_eda_customer_correlation.png).

---

## 4. Preprocessing and cleaning (≈ 500–700 words)

**Purpose.** Document every cleaning decision, justify it, and account for
row loss transparently.

**Key points.**
- Merge the two sheets; tag `source_sheet` for provenance.
- Six sequential cleaning steps, each logged:
  1. Dedup on source columns (excluding `source_sheet`): removes
     within-sheet and sheet-overlap duplicates in one pass.
  2. Drop invoice-prefix `A` (6 bad-debt adjustments).
  3. Drop null `Customer ID` (235,145 surviving after dedup; 22.8% of raw).
  4. Drop non-`C`-prefix negative `Quantity` (policy filter — absorbed
     upstream by null-Customer-ID drop in practice).
  5. Drop customers with zero valid purchases (208 rows from 90
     customers).
- Derived flags preserved on every surviving row:
  `is_cancellation`, `is_admin_code`, `is_valid_purchase`, `is_uk`;
  plus `line_revenue = quantity × price`.
- Returns policy (per project default): cancellations **retained** and
  flagged, Monetary built from valid purchases only; `cancelled_revenue`
  and `net_monetary` computed for profiling.
- Admin `StockCode` blacklist (15 entries: `POST`, `DOT`, `M`, `C2`,
  `D`, `S`, `B`, `BANK CHARGES`, `ADJUST`, `ADJUST2`, `AMAZONFEE`,
  `CRUK`, `PADS`, `TEST`, `GIFT_0001`) — flagged, not dropped.
- Net retention: 1,067,371 → **797,677 rows (74.7%)** across 5,852
  customers, with 776,589 valid-purchase rows and 18,220 cancellation
  rows.
- Snapshot date: `max(invoice_date | is_valid_purchase) + 1 day` =
  **2011-12-10**.

**Tables.**
- **T4.1 Row-loss audit** —
  [outputs/tables/phase2_rowloss.csv](../outputs/tables/phase2_rowloss.csv).
  Show the six-step table verbatim; this is the primary evidence for this
  section.
- **T4.2 Admin StockCode counts** —
  [outputs/tables/phase2_admin_stockcodes.csv](../outputs/tables/phase2_admin_stockcodes.csv).

**Figures.** None strictly required. Optional: a text-flow or
box-arrow cleaning diagram described in prose.

---

## 5. Feature engineering (≈ 700–900 words)

**Purpose.** Describe how the three feature sets (A, B, C) were built and
why they are nested.

**Key points.**
- Customer universe: 5,852 — identical across A, B, C.
- **Set A (RFM, 3 features):** `recency_days`, `frequency`, `monetary`.
- **Set B (+ 6 basic behavioural, 9 features):** `avg_order_value`,
  `avg_basket_size`, `unique_products`, `active_months`, `tenure_days`,
  `avg_interpurchase_days`.
- **Set C (+ 5 full behavioural / return, 14 features):** `cancel_count`,
  `cancelled_revenue`, `return_rate_rows`, `return_rate_value`, `is_uk`.
- Supplementary (not used for clustering): `net_monetary`, `is_single_order`.
- Each feature's exact definition — natural language, formula, data source
  (valid-purchases vs both), engagement direction (↑ / ↓ / ambiguous),
  required transformation.
- Edge cases: single-order customers (`tenure_days = 0`,
  `avg_interpurchase_days` imputed with recency); non-cancellers (return
  features = 0); multi-country customers (`is_uk` via `any`).
- Cross-check with Phase 3b preview matched to floating-point precision
  (max |diff| = 1.46 × 10⁻¹¹ on monetary).
- Distributional summary: seven features with skew > 6 require `log1p`;
  four features are bounded; one is binary; zero-inflation of 57%
  flagged for the four return features.

**Tables.**
- **T5.1 Feature dictionary** — comprehensive 14-row table (+
  supplementary), one row per feature with columns: name, set
  membership (A/B/C), meaning, formula, data source, direction,
  transformation plan. This is the central reference in the report.
- **T5.2 Feature summary stats** —
  [outputs/tables/phase4_feature_stats.csv](../outputs/tables/phase4_feature_stats.csv)
  with mean/median/std/skew/nulls/zeros per feature.
- **T5.3 Validation check results** —
  [outputs/tables/phase4_validation.csv](../outputs/tables/phase4_validation.csv).
  15 checks, all passing.

**Figures.**
- **F5.1 Customer-level histograms (6-panel grid)** — reuse
  [outputs/figures/03_eda_customer_histograms.png](../outputs/figures/03_eda_customer_histograms.png).
- **F5.2 Customer-level correlation heatmap (log1p)** — reuse
  [outputs/figures/03_eda_customer_correlation.png](../outputs/figures/03_eda_customer_correlation.png)
  to motivate Set-B redundancy (`frequency` ↔ `active_months` ρ ≈ 0.97).

---

## 6. Methodology (≈ 600–800 words)

**Purpose.** Describe the preprocessing pipeline, the clustering methods,
and the evaluation protocol. Methods defined here, not introduced in §7.

**Key points.**
- **Preprocessing pipeline (§4.1 of body):** one fitted
  `ColumnTransformer` per feature set, composed of three transformer
  groups — `log1p + winsor(1,99) + scale`, `log1p + scale`, and
  `scale-only` — with the per-feature assignment given in T5.1.
- Rationale for each transformation class (heavy-tail, borderline, bounded
  / binary). Rationale for not winsorizing the rate features.
- Rationale for `StandardScaler` (KMeans / Ward / GMM comparability; full
  GMM covariance is technically scale-invariant but numerically ill-conditioned
  without scaling). Note the `is_uk` asymmetric scaling caveat.
- **Clustering methods.** Exact hyper-parameters (fix the values once, in
  a table).
  - KMeans: `init=k-means++`, `n_init=10`, `max_iter=300`, `tol=1e-4`,
    `random_state=42`.
  - Hierarchical: `scipy.cluster.hierarchy.linkage` with `method="ward"`,
    `metric="euclidean"`, cut via `fcluster(Z, t=k, criterion="maxclust")`.
  - GMM: `covariance_type="full"`, `init_params="kmeans"`, `n_init=5`,
    `max_iter=200`, `tol=1e-3`, `reg_covar=1e-6`, `random_state=42`.
- **PCA for visualization only, not clustering.** Justify: low ambient
  dimensionality (≤14), interpretability preservation, PCA's
  variance-maximizing objective does not guarantee cluster preservation.
- **Evaluation protocol.** Silhouette (Euclidean), Calinski-Harabasz,
  Davies-Bouldin — all on the same scaled matrix. Cross-method ARI / NMI.
  Cross-set ARI / NMI.
- **Model selection rule.** Composite rank (mean of per-metric ranks
  within each `(set, method)` column); ties broken by smaller k for
  parsimony; cluster balance considered post-hoc (min cluster ≥ 1%).

**Tables.**
- **T6.1 Preprocessing policy** —
  [outputs/tables/phase5_preprocess_policy.csv](../outputs/tables/phase5_preprocess_policy.csv).
- **T6.2 Method hyper-parameters** — compact 3-column table, one column
  per method.
- **T6.3 Experimental grid summary** — 3 × 3 × 9 = 81 cells. Dimensions:
  feature set × method × k ∈ 2..10.

**Figures.**
- **F6.1 Pipeline diagram.** A simple block flow: raw xlsx → cleaning →
  feature engineering → preprocessing (×3 sets) → clustering (×3 methods
  × 9 k) → evaluation & selection → visualization/profiling.

---

## 7. Experiments (≈ 700–900 words)

**Purpose.** Report what was run and what the internal-metric grid looked
like, independent of which finalists were chosen.

**Key points.**
- 81 main-grid cells × exactly one fit each. Total grid wall-clock
  time ≈ 45 seconds on a laptop; deterministic given the seed.
- Per-set post-transform diagnostics all passed (mean ≈ 0, std ≈ 1, no
  NaN / Inf); fitted pipelines persisted for reproducibility.
- Three full grids of internal metrics (Silhouette, CH, DB) × 3 sets ×
  3 methods × 9 k. Present as pivot tables.
- Composite-rank winners per `(set, method)` — 9 picks.
- Cluster-balance diagnostics confirm no composite winner produces a
  singleton cluster.
- Cross-method ARI / NMI computed on existing labels (no refitting).
- Cross-set ARI / NMI same.

**Tables.**
- **T7.1 Internal metrics — Silhouette pivot** (9 rows × 9 k cols). From
  [outputs/tables/phase6_metrics_internal.csv](../outputs/tables/phase6_metrics_internal.csv).
- **T7.2 Internal metrics — Calinski-Harabasz pivot** (same).
- **T7.3 Internal metrics — Davies-Bouldin pivot** (same).
- **T7.4 Composite-rank winners** (9 rows) —
  [outputs/tables/phase6_selection_rationale.csv](../outputs/tables/phase6_selection_rationale.csv).
- **T7.5 Cluster-balance diagnostics** —
  [outputs/tables/phase6b_top_candidates.csv](../outputs/tables/phase6b_top_candidates.csv).
- **T7.6 GMM diagnostics (BIC / AIC / converged)** —
  [outputs/tables/phase6_gmm_diagnostics.csv](../outputs/tables/phase6_gmm_diagnostics.csv).
- **T7.7 KMeans diagnostics (inertia)** —
  [outputs/tables/phase6_kmeans_diagnostics.csv](../outputs/tables/phase6_kmeans_diagnostics.csv).
- **T7.8 Cross-method ARI pivot** —
  [outputs/tables/phase6c_cross_method_agreement.csv](../outputs/tables/phase6c_cross_method_agreement.csv).
- **T7.9 Cross-set ARI pivot** —
  [outputs/tables/phase6c_cross_set_agreement.csv](../outputs/tables/phase6c_cross_set_agreement.csv).

**Figures.**
- **F7.1 Silhouette vs k per (set, method).** 3-panel plot (one per set),
  three lines per panel (methods). Not yet produced; generate from
  `phase6_metrics_internal.csv` at report-writing time.
- **F7.2 Davies-Bouldin vs k.** Analogous 3-panel plot.
- **F7.3 Calinski-Harabasz vs k.** Analogous 3-panel plot.
- **F7.4 KMeans elbow per set.** 3-panel inertia-vs-k from
  `phase6_kmeans_diagnostics.csv`.

---

## 8. Results (≈ 1,000–1,500 words — longest section)

**Purpose.** Identify the finalists, present the winning F1 clustering in
depth, and compare finalists across methods and feature sets.

**Key points.**
- **Finalist triage (summary of §7's selection).** Headline: three
  finalists, one per research question.
  - F1 = Set A + KMeans + k = 3 — answers RQ1 (primary).
  - F2 = Set A + Ward + k = 3 — pairs with F1 for RQ3.
  - F3 = Set B + KMeans + k = 2 — contrasts with F1 for RQ2.
- **Visualization of finalists.** PCA + UMAP per finalist; explicit
  commentary on separation vs overlap.
  - F1 / F2 PCA share a basis (95.2% of variance in PC1+PC2);
    F3 is only 76.2%.
  - UMAP for F1 shows 8–10 discrete islands coherently partitioned by
    k = 3 KMeans.
  - F3 UMAP is a single diffuse cloud, confirming loss of discrete
    structure after Set-B features are added.
- **F1 cluster profile.** Size, percentage, per-feature means,
  medians, z-scores vs overall.
- **F1 cluster narratives.** Cluster 0 = Dormant One-time Trialists;
  Cluster 1 = High-Value Loyal Customers; Cluster 2 = Recent Casual
  Shoppers.
- **Pareto:** 30% → 83%. Core commercial finding.
- **Cross-method ARI at F1/F2 pairing:** 0.610 (ARI), 0.639 (NMI).
  Peak ARI at k = 4 is 0.712 — methods agree more finely than the
  selected k.
- **GMM divergence:** ARI vs KMeans stays 0.17–0.31 across Set A;
  silhouette collapses to ≈ 0 at k = 7+.
- **Cross-set ARI:** KMeans Set-A vs Set-B at k = 2 = 0.78 — Set B is
  largely a re-expression of Set A.

**Tables.**
- **T8.1 Finalists (3 rows)** — name, set, method, k, silhouette, CH, DB,
  cluster sizes, revenue share (implied). Derived from
  [outputs/tables/phase7_viz_summary.csv](../outputs/tables/phase7_viz_summary.csv).
- **T8.2 F1 cluster profile (mean + median)** —
  [outputs/tables/phase7b_cluster_profile_F1.csv](../outputs/tables/phase7b_cluster_profile_F1.csv).
- **T8.3 F1 cluster z-scores** —
  [outputs/tables/phase7b_cluster_zscores_F1.csv](../outputs/tables/phase7b_cluster_zscores_F1.csv).
- **T8.4 Cross-method ARI — Set A** — subset of
  [outputs/tables/phase6c_cross_method_agreement.csv](../outputs/tables/phase6c_cross_method_agreement.csv)
  restricted to `set=A`, pivoted to `k × method_pair`.
- **T8.5 Cross-set ARI — KMeans row only** — subset of
  [outputs/tables/phase6c_cross_set_agreement.csv](../outputs/tables/phase6c_cross_set_agreement.csv)
  restricted to `method=kmeans`, pivoted to `k × set_pair`.
- **T8.6 Pareto revenue shares** — 3-row table: cluster, % customers,
  % revenue.

**Figures.**
- **F8.1 F1 combined PCA + UMAP** —
  [outputs/figures/07_combined_F1_A_kmeans_k3.png](../outputs/figures/07_combined_F1_A_kmeans_k3.png)
  (primary visual; put on first page of §8).
- **F8.2 F2 combined PCA + UMAP** —
  [outputs/figures/07_combined_F2_A_hclust_k3.png](../outputs/figures/07_combined_F2_A_hclust_k3.png).
- **F8.3 F3 combined PCA + UMAP** —
  [outputs/figures/07_combined_F3_B_kmeans_k2.png](../outputs/figures/07_combined_F3_B_kmeans_k2.png).
- **F8.4 F1 cluster-profile heatmap** (to be generated): z-score matrix
  from T8.3 as a heatmap — rows = features, cols = clusters, colour scale
  diverging at 0.

---

## 9. Discussion (≈ 1,000–1,200 words)

**Purpose.** Answer the three research questions explicitly, provide the
business interpretation of each cluster, and connect the evidence to the
narrative.

**Key points (research-question synthesis — direct from
`phase7d_findings.md`):**
- **RQ1 → Yes.** Best grid-wide internal metrics on Set A; 3-cluster
  composite winner; balanced; Pareto-shaped; three clusters map to three
  distinct strategies.
- **RQ2 → No, not on this data.** Silhouette decays 0.40 → 0.32 → 0.28;
  cross-set ARI(A, B) = 0.78 for KMeans k=2 shows Set B is a re-expression;
  return features differ by z < 0.1 across F1 clusters.
- **RQ3 → Partial.** KMeans and Ward ARI = 0.61 at k = 3 (peak 0.71 at
  k = 4) — consistent. GMM diverges (ARI 0.17–0.31). Framed as
  method-family rather than method-by-method consistency.

**Key points (business narratives — direct from
`phase7c_business_interpretation.md`):**
- Cluster 0 → Dormant One-time Trialists — reactivation strategy.
- Cluster 1 → High-Value Loyal Customers — retention, relationship
  management, account coverage; upsell by breadth not size; monitor
  sudden changes in return rate.
- Cluster 2 → Recent Casual Shoppers — nurture / conversion; prevent
  slippage into Cluster 0.
- Labels deliberately NOT applied: "High-Return-Risk Customers" (not
  supported by z-scores); "Broad-Category Frequent Buyers" (subsumed by
  "High-Value Loyal").

**Key points (methodological discussion).**
- Why KMeans outperformed on internal metrics — compactness bias of
  silhouette/CH/DB.
- Why GMM is doing something legitimate but different — generative
  density vs discrete partitioning.
- Why high PC1-variance on Set A and low on Set B is consistent with the
  correlation structure observed in §3.

**Tables.**
- **T9.1 Research-question summary** — 3-row table: RQ, answer, primary
  evidence (from `phase7d_findings.md`).
- **T9.2 Cluster narratives summary** — 3-row table: cluster, label,
  signature, recommended strategy.

**Figures.**
- Reuse F8.1 (F1 PCA+UMAP) if space permits — it supports the narrative.
- No new figures strictly required.

---

## 10. Conclusion (≈ 300–400 words)

**Purpose.** Synthesize the contribution in one page. Do not introduce new
material.

**Key points.**
- Restate the three RQ answers in one sentence each.
- The headline commercial finding: **30% of customers → ~83% of revenue,
  identified cleanly by RFM alone**, with F1 producing three
  actionable segments (Dormant / Loyal / Casual).
- The headline methodological finding: KMeans and Ward form a
  mutually-confirming method family on this data; GMM is better treated
  as a diagnostic.
- A one-paragraph pointer to the future-work section: the three
  concrete next steps (bootstrap stability, temporal sequence features,
  downstream outcome validation).

**Tables / figures.** None — concluding prose.

---

## 11. Limitations and future work (≈ 800–1,000 words)

**Purpose.** Bound the generalizability of the findings and suggest
realistic extensions.

**Key points.** Direct from
[reports/phase7e_limitations_future_work.md](phase7e_limitations_future_work.md).

Sub-sections:
- 11.1 Limitations of internal clustering metrics (compactness bias;
  GMM evaluation asymmetry; over-parsimony invisibility).
- 11.2 Preprocessing sensitivity (winsor thresholds, rate features,
  `is_uk`, `active_months`).
- 11.3 Return-handling issues (no invoice linkage, zero-inflation,
  no return-timing).
- 11.4 Time-window dependence (snapshot sensitivity, December
  truncation, right-censoring).
- 11.5 Lack of external ground truth (no churn / LTV label; no
  external validation possible in this dataset).
- 11.6 Richness of customer-behaviour modelling (sequences collapsed to
  means; product hierarchy ignored; geography binary).
- 11.7 Future directions:
  - Temporal sequence features (rolling RFM; point-process models;
    sequence embeddings).
  - Density-based and nonlinear clustering (HDBSCAN; DBSCAN on UMAP;
    spectral).
  - Downstream outcome validation (held-out-window churn; revenue-share
    stability across quarters; A/B testing strategies).
  - Generalisation to other retail datasets (UCI Online Retail I,
    Instacart, multi-retailer meta-analysis).
- 11.8 Small, cost-effective follow-ups (bootstrap ARI; restricted
  return-population analysis; preprocessing sensitivity sweep;
  sub-segmentation of Cluster 1).

**Tables.** None strictly required. Optional **T11.1 Future directions
summary** (8 bullets with expected effort).

**Figures.** None.

---

## 12. References

- UCI Machine Learning Repository: Online Retail II Dataset (Chen, 2019).
- Arthur, D., & Vassilvitskii, S. (2007). *k-means++: The advantages of
  careful seeding.*
- Ward, J. H. (1963). *Hierarchical grouping to optimize an objective
  function.*
- McLachlan, G. J., & Peel, D. (2000). *Finite Mixture Models.*
- Rousseeuw, P. J. (1987). *Silhouettes: A graphical aid to the
  interpretation and validation of cluster analysis.*
- Caliński, T., & Harabasz, J. (1974). *A dendrite method for cluster
  analysis.*
- Davies, D. L., & Bouldin, D. W. (1979). *A cluster separation
  measure.*
- McInnes, L., Healy, J., & Melville, J. (2018). *UMAP: Uniform Manifold
  Approximation and Projection.*
- Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in
  Python.* JMLR.
- Any RFM / retail-segmentation papers cited in §1.

## 13. Appendix

**A. Reproducibility statement.** Python 3.12.10, pandas 3.0.2,
scikit-learn 1.8.0, scipy 1.17.1, matplotlib 3.10.8, seaborn 0.13.2,
umap-learn 0.5.12, pyarrow 23.0.1; random seed 42 throughout; the full
pipeline is a sequence of scripts (`scripts/run_01_inspect.py` through
`scripts/run_07b_profile.py`) and can be re-run against the raw xlsx
without manual intervention. See
[README.md](../README.md) and [requirements.txt](../requirements.txt).

**B. Full metric tables.** Include the three pivots from §7 at full
precision (don't round). Source:
[outputs/tables/phase6_metrics_internal.csv](../outputs/tables/phase6_metrics_internal.csv).

**C. Admin StockCode list used in cleaning.** 15 codes from
[outputs/tables/phase2_admin_stockcodes.csv](../outputs/tables/phase2_admin_stockcodes.csv).

**D. Feature definitions and transformation table (full form).**
Expanded version of T5.1 with formulas.

**E. Preprocessing pipeline serialized form.** Point to
`outputs/models/preprocess_set_{A,B,C}.pkl` and describe how to re-load
and re-transform new data.

---

## Writing guidance (short)

- **Write sections 1, 2, 4, 5, 6 first** (descriptive / methodological).
  They do not depend on interpretation and can be drafted mechanically
  from the outline + tables.
- **Draft sections 3 and 7 next** — they present distribution and metric
  tables and are largely caption-writing work.
- **Save sections 8, 9, 10, 11 for last** — these carry the interpretive
  weight and benefit from having the earlier scaffolding already written.
- **Keep tables thin.** Every artifact referenced above is in CSV form —
  resist the urge to reproduce 81 rows in the body text; use the key
  pivots and refer the reader to the appendix.
- **Every figure needs a caption that states the takeaway in one
  sentence**, not just a description. For F8.1: "F1 clusters form three
  near-linear regions along PC1 (the dominant engagement axis), with
  centroids well-separated and boundaries modestly overlapping."
- **Cross-reference relentlessly.** Every claim in §9–10 should point
  back to a table or figure in §7–8.
- **Target total length ≈ 7,500 words** excluding front matter,
  references, and appendix. Compress §3 and §7 first if over budget —
  both are descriptive.
