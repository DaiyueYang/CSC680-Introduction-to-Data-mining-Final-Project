
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.data_loader import load_all


pd.set_option("display.max_columns", None)
pd.set_option("display.width", 160)

SUMMARY_ROWS: list[dict] = []


def record(issue: str, n_rows: int, total: int, note: str = "") -> None:
    pct = round(n_rows / total * 100, 3) if total else 0.0
    SUMMARY_ROWS.append(
        {"issue": issue, "n_rows": int(n_rows), "pct": pct, "note": note}
    )


def banner(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def main() -> None:
    df = load_all()
    n = len(df)
    print(f"rows: {n:,}")


    n_miss_cust = df["Customer ID"].isna().sum()
    print(f"rows missing Customer ID: {n_miss_cust:,} ({n_miss_cust / n:.2%})")
    record(
        "missing_customer_id",
        n_miss_cust,
        n,
        "customer-level analysis impossible",
    )


    n_miss_desc = df["Description"].isna().sum()
    print(f"rows missing Description: {n_miss_desc:,} ({n_miss_desc / n:.2%})")
    print("\nStockCodes of rows with no Description (top 10):")
    print(
        df.loc[df["Description"].isna(), "StockCode"]
        .astype(str)
        .value_counts()
        .head(10)
    )

    both = df["Description"].isna() & df["Customer ID"].isna()
    print(f"\nrows missing both Description AND Customer ID: {int(both.sum()):,}")
    record("missing_description", n_miss_desc, n, "mostly admin / damaged items")


    neg_q = df["Quantity"] < 0
    zero_q = df["Quantity"] == 0
    print(f"Quantity < 0 : {int(neg_q.sum()):,} ({neg_q.mean():.2%})")
    print(f"Quantity == 0: {int(zero_q.sum()):,} ({zero_q.mean():.2%})")
    print(f"Quantity min / max: {df['Quantity'].min()} / {df['Quantity'].max()}")
    print("\nsample negative-quantity rows:")
    print(df.loc[neg_q].head(5).to_string())

    c_prefix = df["Invoice"].astype(str).str.startswith("C")
    align = (neg_q & c_prefix).sum()
    print(
        f"\nof the {int(neg_q.sum()):,} negative-quantity rows, "
        f"{int(align):,} have C-prefixed invoices (true cancellations)"
    )
    print(
        f"negative-quantity rows WITHOUT C prefix: "
        f"{int((neg_q & ~c_prefix).sum()):,}  <-- anomalous"
    )
    record("quantity_negative", int(neg_q.sum()), n, "returns/cancellations")
    record("quantity_zero", int(zero_q.sum()), n, "no-op line")


    neg_p = df["Price"] < 0
    zero_p = df["Price"] == 0
    print(f"Price < 0 : {int(neg_p.sum()):,}")
    print(f"Price == 0: {int(zero_p.sum()):,} ({zero_p.mean():.2%})")
    print(f"Price min / max: {df['Price'].min()} / {df['Price'].max()}")
    print("\nnegative-price rows (all):")
    print(df.loc[neg_p].to_string())
    print("\ntop StockCodes for Price == 0 rows:")
    print(
        df.loc[zero_p, "StockCode"].astype(str).value_counts().head(10)
    )
    record("price_negative", int(neg_p.sum()), n, "adjustments / errors")
    record("price_zero", int(zero_p.sum()), n, "free items / samples")


    inv_str = df["Invoice"].astype(str)
    prefix = inv_str.str[0]
    print("first-character distribution of Invoice:")
    print(prefix.value_counts(dropna=False))
    c_n = int(c_prefix.sum())
    a_prefix = inv_str.str.startswith("A")
    a_n = int(a_prefix.sum())
    numeric_prefix = prefix.str.isdigit()
    print(f"\n'C' (cancellations): {c_n:,}  ({c_n / n:.2%})")
    print(f"'A' (adjustments)  : {a_n:,}  ({a_n / n:.2%})")
    print(f"numeric            : {int(numeric_prefix.sum()):,}")
    if a_n:
        print("\nA-prefixed rows:")
        print(df.loc[a_prefix].to_string())
    record("invoice_cancellation_C", c_n, n, "returns to be modeled separately")
    record("invoice_adjustment_A", a_n, n, "too few to keep")



    stock = df["StockCode"].astype(str)
    admin_like = stock.isin(
        [
            "POST",
            "DOT",
            "M",
            "BANK CHARGES",
            "AMAZONFEE",
            "CRUK",
            "PADS",
            "C2",
            "D",
            "S",
            "B",
            "TEST",
            "gift_0001",
            "ADJUST",
            "ADJUST2",
        ]
    )

    short_nonproduct = stock.str.len() <= 4
    lowercase_codes = stock != stock.str.upper()

    not_product_like = ~stock.str.match(r"^\d{5}[A-Z]?$", na=False)
    print("StockCode admin/non-product candidates (counts):")
    print(df.loc[not_product_like, "StockCode"].astype(str).value_counts().head(30))
    print(f"\nrows where admin_like StockCode list matches: {int(admin_like.sum()):,}")
    print(f"rows with lowercase StockCode: {int(lowercase_codes.sum()):,}")


    q_abs = df["Quantity"].abs()
    p_abs = df["Price"].abs()
    q_extreme = (q_abs >= 10000).sum()
    p_extreme = (p_abs >= 1000).sum()
    print(f"\n|Quantity| >= 10,000: {int(q_extreme):,}")
    print(f"|Price|    >= 1,000 : {int(p_extreme):,}")


    rev = df["Quantity"] * df["Price"]
    neg_rev_not_cancel = ((rev < 0) & ~c_prefix).sum()
    print(f"revenue < 0 on NON-cancellation rows: {int(neg_rev_not_cancel):,}")

    record("admin_stockcode_blacklist", int(admin_like.sum()), n, "not product")
    record(
        "stockcode_non_product_pattern",
        int(not_product_like.sum()),
        n,
        "needs manual review, includes admin codes",
    )
    record("quantity_abs_ge_10000", int(q_extreme), n, "outliers")
    record("price_abs_ge_1000", int(p_extreme), n, "outliers")
    record(
        "negative_revenue_no_cancel_flag",
        int(neg_rev_not_cancel),
        n,
        "data errors not attributable to C prefix",
    )


    source_cols = [c for c in df.columns if c != "source_sheet"]
    dup_full = int(df.duplicated().sum())
    dup_src = int(df.duplicated(subset=source_cols).sum())
    dup_by_key = int(
        df.duplicated(subset=["Invoice", "StockCode", "Quantity", "Price"]).sum()
    )
    print(f"exact duplicates (all cols incl. source_sheet): {dup_full:,}")
    print(f"exact duplicates on source columns only       : {dup_src:,}")
    print(
        f"duplicates by (Invoice, StockCode, Quantity, Price): {dup_by_key:,}"
    )
    record("duplicate_rows_full", dup_full, n, "within-sheet exact duplicates")
    record(
        "duplicate_rows_source_cols",
        dup_src,
        n,
        "includes ~sheet-overlap duplicates",
    )


    d = df["InvoiceDate"]
    print(f"dtype: {d.dtype}")
    print(f"NaT count: {int(d.isna().sum()):,}")
    print(f"min: {d.min()}   max: {d.max()}")
    future = d > pd.Timestamp("2012-01-01")
    too_early = d < pd.Timestamp("2009-01-01")
    print(f"rows with date > 2012-01-01: {int(future.sum()):,}")
    print(f"rows with date < 2009-01-01: {int(too_early.sum()):,}")


    print("\nhour-of-day distribution (top 8):")
    print(d.dt.hour.value_counts().sort_index().to_string())
    print("\nday-of-week distribution (0=Mon ... 6=Sun):")
    print(d.dt.dayofweek.value_counts().sort_index().to_string())


    print("\nsheet vs year (should align cleanly):")
    print(
        pd.crosstab(df["source_sheet"], d.dt.year).to_string()
    )
    record("date_is_nat", int(d.isna().sum()), n, "")
    record("date_out_of_expected_range", int((future | too_early).sum()), n, "")


    summary = pd.DataFrame(SUMMARY_ROWS)
    print(summary.to_string(index=False))

    out_path = config.OUT_TABLES / "phase1_diagnostics.csv"
    summary.to_csv(out_path, index=False)
    print(f"\nwrote {out_path}")


if __name__ == "__main__":
    main()
