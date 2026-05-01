
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.data_loader import list_sheets, load_all


pd.set_option("display.max_columns", None)
pd.set_option("display.width", 140)


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:

    print(f"file:   {config.RAW_XLSX}")
    print(f"sheets: {list_sheets()}")
    df = load_all()
    print(f"loaded rows: {len(df):,}")


    print(f"rows x cols: {df.shape}")


    for i, c in enumerate(df.columns):
        print(f"  [{i}] {c!r}")






    miss = df.isna().sum()
    miss_pct = (miss / len(df) * 100).round(2)
    print(
        pd.DataFrame({"n_missing": miss, "pct_missing": miss_pct})
        .sort_values("n_missing", ascending=False)
        .to_string()
    )


    dup_all = df.duplicated().sum()
    dup_noscan = df.drop(columns=["source_sheet"]).duplicated().sum()
    print(f"exact duplicates (incl. source_sheet tag): {dup_all:,}")
    print(f"exact duplicates (ignoring source_sheet):  {dup_noscan:,}")


    checks = [
        "Invoice",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "Price",
        "Customer ID",
        "Country",
    ]
    rows = []
    for col in checks:
        if col not in df.columns:
            continue
        s = df[col]
        rows.append(
            {
                "column": col,
                "dtype": str(s.dtype),
                "n_unique": s.nunique(dropna=True),
                "n_missing": int(s.isna().sum()),
                "example": s.dropna().iloc[0] if s.notna().any() else None,
            }
        )
    print(pd.DataFrame(rows).to_string(index=False))


    print("\ncomposite-key uniqueness:")
    print(
        f"  (Invoice)                               unique rows: "
        f"{df.drop_duplicates(subset=['Invoice']).shape[0]:,}"
    )
    print(
        f"  (Invoice, StockCode)                    unique rows: "
        f"{df.drop_duplicates(subset=['Invoice', 'StockCode']).shape[0]:,}"
    )
    print(
        f"  (Invoice, StockCode, Quantity, Price)   unique rows: "
        f"{df.drop_duplicates(subset=['Invoice', 'StockCode', 'Quantity', 'Price']).shape[0]:,}"
    )


if __name__ == "__main__":
    main()
