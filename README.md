# Customer Segmentation on Online Retail II

Final project for a data-mining course. Unsupervised customer segmentation
on the UCI Online Retail II dataset using RFM and behavioral features,
compared across KMeans, Ward hierarchical clustering, and Gaussian Mixture
Models.

## Research questions

1. Can RFM features alone identify meaningful customer groups?
2. Do behavioral and return features improve segmentation stability and
   interpretability?
3. Are results consistent across KMeans, Ward, and GMM?

## Headline finding

Approximately **30% of customers generate about 83% of revenue**, and
KMeans on the three RFM features at k = 3 isolates that 30% cleanly
enough to drive three distinct business strategies (reactivation,
retention, nurture). Adding behavioral and return features did not improve
the segmentation; KMeans and Ward agree strongly (ARI ≈ 0.61 at k = 3);
GMM is better understood as solving a density-modelling question rather
than a discrete-partition one.

## Quick reproduction

Requires Python 3.12. From the project root:

```bash
pip install -r requirements.txt
```

Place the raw dataset at `data/raw/online_retail_II.xlsx` (download from the
[UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)).

Run the full pipeline:

```bash
python -m scripts.run_01_inspect
python -m scripts.run_01b_diagnose
python -m scripts.run_02_clean
python -m scripts.run_03_eda
python -m scripts.run_03b_customer_eda
python -m scripts.run_04_features
python -m scripts.run_05_preprocess
python -m scripts.run_06_clustering
python -m scripts.run_06b_analyze
python -m scripts.run_06c_cross_method
python -m scripts.run_07_visualize
python -m scripts.run_07b_profile
```

Total wall-clock time is under four minutes on a modern laptop. The random
seed is fixed at 42 in [src/config.py](src/config.py), so outputs are
deterministic.

## Folder layout

```
src/            library modules (config, cleaning, features,
                preprocess, clustering, viz, data_loader)
scripts/        12 numbered phase scripts — each an entry point
data/raw/       immutable source xlsx
data/interim/   cleaned transactions (regenerated at runtime)
data/processed/ customer-level feature sets (regenerated at runtime)
outputs/figures all plots used in the report
outputs/tables  all tables used in the report
outputs/models  fitted preprocessing pipelines + long-format labels
reports/        report (English + Chinese), outline, appendices
```

## Key design choices

- **Snapshot date** for Recency is `max(invoice_date | is_valid_purchase) + 1 day`, which evaluates to `2011-12-10`.
- **Returns** are retained in the cleaned table with an `is_cancellation` flag rather than dropped. Monetary is always computed on valid purchases only; a supplementary `net_monetary` column is kept for profiling.
- **Preprocessing** per feature set is `log1p` + 1%/99% winsorization + StandardScaler on heavy-tail columns, `log1p` + StandardScaler on borderline ones, and StandardScaler alone on bounded / binary columns. Policy documented in [outputs/tables/phase5_preprocess_policy.csv](outputs/tables/phase5_preprocess_policy.csv).
- **k range** is 2 to 10 for every (feature set, method) combination.
- **Model selection** uses a composite rank over Silhouette, Calinski-Harabasz, and Davies-Bouldin within each (set, method) column, with ties broken by smaller k for parsimony.

## Reproducibility

- [src/config.py](src/config.py) holds the single random seed (42) and all file paths.
- Fitted preprocessing pipelines are serialized to `outputs/models/preprocess_set_{A,B,C}.pkl` and verified with a round-trip read test in [scripts/run_05_preprocess.py](scripts/run_05_preprocess.py).
- Every figure and table referenced in the report traces back to exactly one CSV/PNG produced by exactly one script. See [reports/submission_package.md](reports/submission_package.md) for the full mapping.

## Requirements

See [requirements.txt](requirements.txt). Key dependencies: pandas ≥ 2.0,
scikit-learn ≥ 1.3, scipy ≥ 1.11, umap-learn ≥ 0.5, pyarrow ≥ 14.0,
matplotlib ≥ 3.7, seaborn ≥ 0.12.

## Where to start reading

- For the finalized report, open [reports/final_report.md](reports/final_report.md).
- For a detailed, section-by-section plan of the report, see [reports/final_report_outline.md](reports/final_report_outline.md).
- For the answers to the three research questions with evidence, see [reports/phase7d_findings.md](reports/phase7d_findings.md).
- For the business interpretation of the three clusters, see [reports/phase7c_business_interpretation.md](reports/phase7c_business_interpretation.md).
- For submission packaging (what to zip, what to exclude), see [reports/submission_package.md](reports/submission_package.md).
