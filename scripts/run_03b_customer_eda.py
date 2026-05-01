
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.viz import save_fig, set_style

set_style()


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def build_customer_summary(valid: pd.DataFrame) -> tuple[pd.DataFrame, pd.Timestamp]:


    snapshot_date = (valid["invoice_date"].max() + pd.Timedelta(days=1)).normalize()


    tmp = valid.copy()
    tmp["year_month"] = tmp["invoice_date"].dt.to_period("M").astype(str)

    summary = (
        tmp.groupby("customer_id", observed=True)
        .agg(
            num_orders=("invoice", "nunique"),
            total_spending=("line_revenue", "sum"),
            total_items=("quantity", "sum"),
            unique_products=("stock_code", "nunique"),
            active_months=("year_month", "nunique"),
            last_purchase=("invoice_date", "max"),
        )
        .reset_index()
    )


    summary["recency_days"] = (
        (snapshot_date - summary["last_purchase"]).dt.days.astype(int)
    )
    summary = summary.drop(columns=["last_purchase"])


    assert summary["customer_id"].is_unique, "customer_id must be unique"
    assert (summary["num_orders"] >= 1).all(), "every customer has >=1 order"
    assert (summary["total_spending"] > 0).all(), "monetary should be positive"
    assert (summary["recency_days"] >= 0).all(), "recency must be non-negative"

    return summary, snapshot_date


VARIABLES = [
    ("num_orders", "number of orders"),
    ("total_spending", "total spending (£)"),
    ("total_items", "total items purchased"),
    ("unique_products", "unique products"),
    ("active_months", "active months"),
    ("recency_days", "recency (days)"),
]


def section_summary_stats(summary: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c, _ in VARIABLES]
    stats = (
        summary[cols]
        .describe(percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
        .T
    )
    stats["skew"] = summary[cols].skew().values
    stats["kurtosis"] = summary[cols].kurt().values

    iqr = stats["75%"] - stats["25%"]
    upper_fence = stats["75%"] + 1.5 * iqr
    outlier_counts = {
        c: int((summary[c] > upper_fence.loc[c]).sum()) for c in cols
    }
    stats["n_upper_outliers"] = pd.Series(outlier_counts)
    stats["pct_upper_outliers"] = (
        stats["n_upper_outliers"] / len(summary) * 100
    ).round(2)

    return stats


def section_histograms(summary: pd.DataFrame) -> None:

    fig, axes = plt.subplots(3, 2, figsize=(11, 11))
    for ax, (col, label) in zip(axes.flat, VARIABLES):
        vals = summary[col].astype(float)
        skew = vals.skew()

        if skew > 2:
            ax.hist(np.log1p(vals), bins=50, color="#3b82f6", alpha=0.85)
            ax.set_xlabel(f"log1p({label})")
            ax.set_title(f"{label}   (log1p, raw skew={skew:.2f})")
        else:
            ax.hist(vals, bins=50, color="#10b981", alpha=0.85)
            ax.set_xlabel(label)
            ax.set_title(f"{label}   (linear, skew={skew:.2f})")
        ax.set_ylabel("customers")
    fig.suptitle(
        "Customer-level distributions — log1p used where skew > 2",
        fontsize=12,
    )
    path = save_fig(fig, "03_eda_customer_histograms.png")
    print(f"wrote {path}")


def section_boxplots(summary: pd.DataFrame) -> None:

    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for ax, (col, label) in zip(axes.flat, VARIABLES):
        vals = summary[col].astype(float)
        skew = vals.skew()
        data = np.log1p(vals) if skew > 2 else vals
        ax.boxplot(
            data,
            vert=True,
            widths=0.5,
            flierprops={"marker": "o", "markersize": 2, "alpha": 0.3},
        )
        suffix = " (log1p)" if skew > 2 else ""
        ax.set_title(f"{label}{suffix}")
        ax.set_xticks([])
    fig.suptitle(
        "Customer-level boxplots — same log1p treatment as histograms",
        fontsize=12,
    )
    path = save_fig(fig, "03_eda_customer_boxplots.png")
    print(f"wrote {path}")


def section_pairplot_small(summary: pd.DataFrame) -> None:

    cols = [c for c, _ in VARIABLES]
    transformed = summary[cols].copy()


    for c in cols:
        transformed[c] = np.log1p(transformed[c])
    corr = transformed.corr()

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr.values, vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="right")
    ax.set_yticks(range(len(cols)))
    ax.set_yticklabels(cols)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(
                j, i, f"{corr.values[i, j]:.2f}",
                ha="center", va="center", color="black", fontsize=9,
            )
    fig.colorbar(im, ax=ax, shrink=0.8, label="Pearson (log1p)")
    ax.set_title("Pairwise correlation — log1p variables")
    path = save_fig(fig, "03_eda_customer_correlation.png")
    print(f"wrote {path}")


def main() -> None:
    valid = pd.read_parquet(config.DATA_INTERIM / "transactions_valid.parquet")
    print(f"valid rows: {len(valid):,}   customers: {valid['customer_id'].nunique():,}")

    summary, snapshot_date = build_customer_summary(valid)
    print(f"snapshot date: {snapshot_date.date()}")
    print(f"summary shape: {summary.shape}")

    out_csv = config.DATA_INTERIM / "customer_summary_preview.csv"
    summary.to_csv(out_csv, index=False)
    print(f"\nwrote {out_csv}")

    stats = section_summary_stats(summary)
    stats_path = config.OUT_TABLES / "phase3_customer_summary_stats.csv"
    stats.round(4).to_csv(stats_path)
    print(f"\nwrote {stats_path}")

    section_histograms(summary)
    section_boxplots(summary)
    section_pairplot_small(summary)

    print(
        "Customer summary + 3 figures + stats table saved under data/interim and outputs/."
    )


if __name__ == "__main__":
    main()
