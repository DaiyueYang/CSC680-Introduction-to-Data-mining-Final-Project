
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.viz import save_fig, set_style


set_style()
sns.set_palette("deep")


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def section_1_descriptive(valid: pd.DataFrame, clean: pd.DataFrame) -> None:


    n_rows = len(clean)
    n_valid = len(valid)
    n_cancel = int(clean["is_cancellation"].sum())
    n_admin = int(clean["is_admin_code"].sum())
    n_invoices = clean["invoice"].nunique()
    n_valid_invoices = valid["invoice"].nunique()
    n_customers = valid["customer_id"].nunique()
    n_products = valid["stock_code"].nunique()
    date_min = valid["invoice_date"].min()
    date_max = valid["invoice_date"].max()
    total_revenue = float(valid["line_revenue"].sum())

    headline = {
        "cleaned_rows": n_rows,
        "valid_purchase_rows": n_valid,
        "cancellation_rows": n_cancel,
        "admin_rows": n_admin,
        "unique_invoices (all)": n_invoices,
        "unique_invoices (valid)": n_valid_invoices,
        "unique_customers": n_customers,
        "unique_products (valid)": n_products,
        "date_min": date_min,
        "date_max": date_max,
        "total_valid_revenue": round(total_revenue, 2),
    }


    desc = (
        valid[["quantity", "price", "line_revenue"]]
        .describe(percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
        .T
    )
    desc["skew"] = valid[["quantity", "price", "line_revenue"]].skew().values
    desc["kurtosis"] = valid[["quantity", "price", "line_revenue"]].kurt().values
    print("\nvalid-purchase numeric summary (with skew / kurtosis):")


    out_head = config.OUT_TABLES / "phase3_eda_headline.csv"
    out_desc = config.OUT_TABLES / "phase3_eda_describe.csv"
    pd.Series(headline).to_csv(out_head, header=["value"])
    desc.round(4).to_csv(out_desc)
    print(f"\nwrote {out_head}")
    print(f"wrote {out_desc}")


def _hist_with_log(ax_lin, ax_log, values: pd.Series, title: str, color: str) -> None:

    lo, hi = values.quantile([0.01, 0.99])
    trimmed = values[(values >= lo) & (values <= hi)]
    ax_lin.hist(trimmed, bins=60, color=color, alpha=0.85)
    ax_lin.set_title(f"{title} — linear (1-99%%)")
    ax_lin.set_xlabel(title)
    ax_lin.set_ylabel("count")

    logv = np.log1p(values[values > 0])
    ax_log.hist(logv, bins=60, color=color, alpha=0.85)
    ax_log.set_title(f"{title} — log1p")
    ax_log.set_xlabel(f"log1p({title})")
    ax_log.set_ylabel("count")


def section_2_distributions(valid: pd.DataFrame) -> None:

    variables = [
        ("quantity", "Quantity", "#3b82f6"),
        ("price", "Unit Price", "#10b981"),
        ("line_revenue", "Line Revenue", "#ef4444"),
    ]

    for col, pretty, color in variables:
        s = valid[col]
        print(
            f"\n{pretty:12s}  min={s.min():.2f}  median={s.median():.2f}  "
            f"mean={s.mean():.2f}  99%={s.quantile(0.99):.2f}  "
            f"max={s.max():.2f}  skew={s.skew():.2f}"
        )
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        _hist_with_log(axes[0], axes[1], s, pretty, color)
        path = save_fig(fig, f"03_eda_dist_{col}.png")
        print(f"wrote {path}")


def section_3_time(valid: pd.DataFrame) -> None:

    df = valid.copy()
    df["date"] = df["invoice_date"].dt.date
    df["month"] = df["invoice_date"].dt.to_period("M").astype(str)
    df["dow"] = df["invoice_date"].dt.dayofweek
    df["hour"] = df["invoice_date"].dt.hour


    daily = (
        df.groupby("date")
        .agg(
            line_items=("invoice", "size"),
            invoices=("invoice", "nunique"),
            revenue=("line_revenue", "sum"),
        )
        .reset_index()
    )
    daily["date"] = pd.to_datetime(daily["date"])

    monthly = (
        df.groupby("month")
        .agg(
            line_items=("invoice", "size"),
            invoices=("invoice", "nunique"),
            revenue=("line_revenue", "sum"),
            customers=("customer_id", "nunique"),
        )
        .reset_index()
    )
    monthly.to_csv(config.OUT_TABLES / "phase3_monthly_activity.csv", index=False)
    print(f"\nwrote {config.OUT_TABLES / 'phase3_monthly_activity.csv'}")


    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(daily["date"], daily["line_items"], lw=0.8, color="#3b82f6")
    ax.set_title("Daily line-item count (valid purchases)")
    ax.set_ylabel("line items / day")
    ax.set_xlabel("date")
    save_fig(fig, "03_eda_time_daily_lineitems.png")


    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(daily["date"], daily["invoices"], lw=0.8, color="#10b981")
    ax.set_title("Daily unique-invoice count (valid purchases)")
    ax.set_ylabel("invoices / day")
    ax.set_xlabel("date")
    save_fig(fig, "03_eda_time_daily_invoices.png")


    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(daily["date"], daily["revenue"], lw=0.8, color="#ef4444")
    ax.set_title("Daily revenue £ (valid purchases)")
    ax.set_ylabel("revenue (£)")
    ax.set_xlabel("date")
    save_fig(fig, "03_eda_time_daily_revenue.png")


    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
    axes[0].bar(monthly["month"], monthly["invoices"], color="#10b981")
    axes[0].set_ylabel("unique invoices")
    axes[0].set_title("Monthly invoices")
    axes[1].bar(monthly["month"], monthly["revenue"], color="#ef4444")
    axes[1].set_ylabel("revenue (£)")
    axes[1].set_title("Monthly revenue")
    axes[2].bar(monthly["month"], monthly["customers"], color="#6366f1")
    axes[2].set_ylabel("unique customers")
    axes[2].set_title("Monthly active customers")
    for ax in axes:
        ax.tick_params(axis="x", rotation=90)
    save_fig(fig, "03_eda_time_monthly.png")


    heat = (
        df.pivot_table(
            index="dow", columns="hour", values="invoice", aggfunc="size"
        )
        .fillna(0)
        .astype(int)
    )
    heat.index = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    fig, ax = plt.subplots(figsize=(11, 3.8))
    sns.heatmap(heat, cmap="viridis", cbar_kws={"label": "line items"}, ax=ax)
    ax.set_title("Transaction intensity — weekday × hour (valid purchases)")
    ax.set_xlabel("hour of day")
    ax.set_ylabel("")
    save_fig(fig, "03_eda_time_weekday_hour_heatmap.png")

    print("wrote 5 time-series figures")


def section_4_returns(
    clean: pd.DataFrame, cancellations: pd.DataFrame, valid: pd.DataFrame
) -> None:

    n_cancel = len(cancellations)
    n_valid = len(valid)
    cancel_abs_value = float(cancellations["line_revenue"].abs().sum())
    valid_value = float(valid["line_revenue"].sum())
    cancel_rate_rows = n_cancel / (n_cancel + n_valid)
    cancel_rate_value = cancel_abs_value / valid_value

    summary = {
        "cancellation_rows": n_cancel,
        "valid_purchase_rows": n_valid,
        "cancellation_row_rate": round(cancel_rate_rows, 4),
        "cancellation_abs_value": round(cancel_abs_value, 2),
        "valid_value": round(valid_value, 2),
        "cancellation_value_rate": round(cancel_rate_value, 4),
        "unique_customers_with_any_cancellation": cancellations["customer_id"].nunique(),
    }


    def _monthly(df: pd.DataFrame, key: str) -> pd.DataFrame:
        m = df.copy()
        m["month"] = m["invoice_date"].dt.to_period("M").astype(str)
        agg = (
            m.groupby("month")
            .agg(n_rows=("invoice", "size"), abs_value=("line_revenue", lambda s: s.abs().sum()))
            .reset_index()
        )
        agg["kind"] = key
        return agg

    mv_valid = _monthly(valid, "valid")
    mv_cancel = _monthly(cancellations, "cancellation")
    monthly = pd.concat([mv_valid, mv_cancel], ignore_index=True)
    monthly.to_csv(config.OUT_TABLES / "phase3_monthly_cancel_vs_valid.csv", index=False)

    pivot_rows = monthly.pivot(index="month", columns="kind", values="n_rows").fillna(0)
    pivot_rows["cancel_row_rate"] = pivot_rows["cancellation"] / (
        pivot_rows["cancellation"] + pivot_rows["valid"]
    )


    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.bar(pivot_rows.index, pivot_rows["cancellation"], color="#f59e0b")
    ax.set_title("Cancellation line-items per month")
    ax.set_ylabel("cancellation rows")
    ax.tick_params(axis="x", rotation=90)
    save_fig(fig, "03_eda_returns_monthly_count.png")


    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(pivot_rows.index, pivot_rows["cancel_row_rate"], marker="o", color="#b91c1c")
    ax.set_title("Monthly cancellation rate (rows cancelled / total transaction rows)")
    ax.set_ylabel("rate")
    ax.tick_params(axis="x", rotation=90)
    save_fig(fig, "03_eda_returns_monthly_rate.png")


    top_cancel = (
        cancellations.groupby("stock_code")
        .agg(n_rows=("invoice", "size"), abs_value=("line_revenue", lambda s: s.abs().sum()))
        .sort_values("n_rows", ascending=False)
        .head(15)
        .reset_index()
    )
    top_cancel.to_csv(config.OUT_TABLES / "phase3_top_cancelled_products.csv", index=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top_cancel["stock_code"][::-1], top_cancel["n_rows"][::-1], color="#7c3aed")
    ax.set_title("Top 15 cancelled products (by cancellation-line count)")
    ax.set_xlabel("cancellation lines")
    save_fig(fig, "03_eda_returns_top_products.png")


    per_cust = (
        cancellations.groupby("customer_id").size().rename("cancellation_count")
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(np.log1p(per_cust), bins=40, color="#db2777")
    ax.set_title(
        f"Cancellation counts per customer (log1p) — "
        f"{len(per_cust):,} customers have ≥1 cancellation"
    )
    ax.set_xlabel("log1p(cancellation count)")
    ax.set_ylabel("customers")
    save_fig(fig, "03_eda_returns_per_customer.png")

    print("wrote 4 return/cancellation figures")


def main() -> None:
    clean = pd.read_parquet(config.DATA_INTERIM / "transactions_clean.parquet")
    valid = pd.read_parquet(config.DATA_INTERIM / "transactions_valid.parquet")
    cancel = pd.read_parquet(config.DATA_INTERIM / "transactions_cancellations.parquet")
    print(f"clean: {clean.shape}   valid: {valid.shape}   cancel: {cancel.shape}")

    section_1_descriptive(valid, clean)
    section_2_distributions(valid)
    section_3_time(valid)
    section_4_returns(clean, cancel, valid)

    print(f"figures: {config.OUT_FIGURES}")
    print(f"tables : {config.OUT_TABLES}")


if __name__ == "__main__":
    main()
