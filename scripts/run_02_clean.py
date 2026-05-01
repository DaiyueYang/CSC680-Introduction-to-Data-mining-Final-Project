
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.cleaning import clean_transactions
from src.data_loader import load_all


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:

    raw = load_all()
    print(f"raw shape: {raw.shape}")


    result = clean_transactions(raw)
    clean = result.clean
    print(f"cleaned shape:         {clean.shape}")
    print(f"valid purchase rows:   {len(result.valid):,}")
    print(f"cancellation rows:     {len(result.cancellations):,}")
    print(f"admin-code rows:       {int(clean['is_admin_code'].sum()):,}")
    print(f"customers (universe):  {len(result.universe):,}")
    print(f"snapshot date (max+1): {result.meta['snapshot_date'].date()}")


    config.DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    config.OUT_TABLES.mkdir(parents=True, exist_ok=True)

    clean_path = config.DATA_INTERIM / "transactions_clean.parquet"
    valid_path = config.DATA_INTERIM / "transactions_valid.parquet"
    cancel_path = config.DATA_INTERIM / "transactions_cancellations.parquet"
    universe_path = config.DATA_INTERIM / "customer_universe.csv"
    rowloss_path = config.OUT_TABLES / "phase2_rowloss.csv"
    admin_path = config.OUT_TABLES / "phase2_admin_stockcodes.csv"

    clean.to_parquet(clean_path, index=False)
    result.valid.to_parquet(valid_path, index=False)
    result.cancellations.to_parquet(cancel_path, index=False)
    result.universe.to_csv(universe_path, index=False)
    result.rowloss.to_csv(rowloss_path, index=False)
    result.admin_counts.to_csv(admin_path, index=False)

    for p in [
        clean_path,
        valid_path,
        cancel_path,
        universe_path,
        rowloss_path,
        admin_path,
    ]:
        print(f"  wrote {p}")


    reread = pd.read_parquet(clean_path)
    assert reread.shape == clean.shape, "round-trip shape mismatch"
    assert list(reread.columns) == list(clean.columns), "round-trip column mismatch"
    print(f"re-read transactions_clean.parquet OK, shape = {reread.shape}")





if __name__ == "__main__":
    main()
