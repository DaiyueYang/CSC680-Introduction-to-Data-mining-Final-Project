
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd


ADMIN_STOCKCODES: frozenset[str] = frozenset(
    {
        "POST",
        "DOT",
        "M",
        "C2",
        "D",
        "S",
        "B",
        "BANK CHARGES",
        "ADJUST",
        "ADJUST2",
        "AMAZONFEE",
        "CRUK",
        "PADS",
        "TEST",
        "GIFT_0001",
    }
)


SOURCE_COLS: list[str] = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
]


@dataclass
class CleaningResult:
    clean: pd.DataFrame
    valid: pd.DataFrame
    cancellations: pd.DataFrame
    universe: pd.DataFrame
    rowloss: pd.DataFrame
    admin_counts: pd.DataFrame
    meta: dict[str, Any] = field(default_factory=dict)


def _log_step(log: list[dict], rule: str, before: int, after: int) -> None:

    removed = before - after
    pct = (removed / before * 100) if before else 0.0
    log.append(
        {
            "step": len(log) + 1,
            "rule": rule,
            "rows_before": before,
            "rows_removed": removed,
            "rows_after": after,
            "pct_removed": round(pct, 3),
        }
    )


def clean_transactions(df_raw: pd.DataFrame) -> CleaningResult:

    log: list[dict] = []
    df = df_raw.copy()


    n0 = len(df)
    _log_step(log, "0. initial load (both sheets merged)", n0, n0)


    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="raise")


    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
    df["Country"] = df["Country"].astype(str).str.strip()
    df["Invoice"] = df["Invoice"].astype(str).str.strip()


    before = len(df)
    df = df.drop_duplicates(subset=SOURCE_COLS, keep="first").reset_index(drop=True)
    _log_step(log, "1. drop exact duplicates on source columns", before, len(df))


    before = len(df)
    a_mask = df["Invoice"].str.startswith("A", na=False)
    df = df.loc[~a_mask].reset_index(drop=True)
    _log_step(log, "2. drop invoice prefix 'A' (bad-debt adjustments)", before, len(df))


    before = len(df)
    df = df.loc[df["Customer ID"].notna()].reset_index(drop=True)
    df["Customer ID"] = df["Customer ID"].astype("Int64")
    _log_step(log, "3. drop null Customer ID", before, len(df))


    before = len(df)
    neg_not_cancel = (df["Quantity"] < 0) & (~df["Invoice"].str.startswith("C"))
    df = df.loc[~neg_not_cancel].reset_index(drop=True)
    _log_step(log, "4. drop negative Quantity without 'C' prefix", before, len(df))


    df["is_cancellation"] = df["Invoice"].str.startswith("C", na=False)
    df["is_admin_code"] = df["StockCode"].isin(ADMIN_STOCKCODES)
    df["line_revenue"] = df["Quantity"] * df["Price"]
    df["is_valid_purchase"] = (
        (~df["is_cancellation"])
        & (~df["is_admin_code"])
        & (df["Quantity"] > 0)
        & (df["Price"] > 0)
    )
    df["is_uk"] = df["Country"] == "United Kingdom"


    before = len(df)
    purchasers = df.loc[df["is_valid_purchase"], "Customer ID"].unique()
    valid_customers = set(purchasers.tolist())
    df = df.loc[df["Customer ID"].isin(valid_customers)].reset_index(drop=True)
    _log_step(log, "5. drop customers with zero valid purchases", before, len(df))


    df = df.rename(
        columns={
            "Invoice": "invoice",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "Price": "price",
            "Customer ID": "customer_id",
            "Country": "country",
        }
    )


    valid = df.loc[df["is_valid_purchase"]].reset_index(drop=True)
    cancellations = df.loc[df["is_cancellation"]].reset_index(drop=True)
    universe = pd.DataFrame({"customer_id": sorted(valid_customers)})
    rowloss = pd.DataFrame(log)
    admin_counts = (
        df.loc[df["is_admin_code"], "stock_code"]
        .value_counts()
        .rename_axis("stock_code")
        .reset_index(name="n_rows")
    )

    meta = {
        "raw_rows": n0,
        "clean_rows": len(df),
        "valid_rows": len(valid),
        "cancellation_rows": len(cancellations),
        "n_customers": len(universe),
        "snapshot_date": (valid["invoice_date"].max() + pd.Timedelta(days=1)).normalize(),
    }

    return CleaningResult(
        clean=df,
        valid=valid,
        cancellations=cancellations,
        universe=universe,
        rowloss=rowloss,
        admin_counts=admin_counts,
        meta=meta,
    )
