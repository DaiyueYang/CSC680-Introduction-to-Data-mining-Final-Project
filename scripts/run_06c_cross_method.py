
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config


def banner(t: str) -> None:
    print("\n" + "=" * 72)
    print(t)
    print("=" * 72)


def main() -> None:
    labels_all = pd.read_csv(config.OUT_MODELS / "phase6_all_labels.csv")

    rows = []
    for (s, k), g in labels_all.groupby(["set", "k"]):
        pivot = g.pivot_table(
            index="customer_id", columns="method", values="cluster"
        ).dropna()
        for a, b in combinations(pivot.columns, 2):
            rows.append(
                {
                    "set": s,
                    "k": k,
                    "method_a": a,
                    "method_b": b,
                    "ari": round(adjusted_rand_score(pivot[a], pivot[b]), 4),
                    "nmi": round(normalized_mutual_info_score(pivot[a], pivot[b]), 4),
                }
            )
    cross_method = pd.DataFrame(rows)
    out_a = config.OUT_TABLES / "phase6c_cross_method_agreement.csv"
    cross_method.to_csv(out_a, index=False)

    print(
        cross_method.pivot_table(
            index=["set", "k"], columns=["method_a", "method_b"], values="ari"
        ).round(3).to_string()
    )

    rows = []
    for (m, k), g in labels_all.groupby(["method", "k"]):
        pivot = g.pivot_table(
            index="customer_id", columns="set", values="cluster"
        ).dropna()
        for a, b in combinations(pivot.columns, 2):
            rows.append(
                {
                    "method": m,
                    "k": k,
                    "set_a": a,
                    "set_b": b,
                    "ari": round(adjusted_rand_score(pivot[a], pivot[b]), 4),
                    "nmi": round(normalized_mutual_info_score(pivot[a], pivot[b]), 4),
                }
            )
    cross_set = pd.DataFrame(rows)
    out_b = config.OUT_TABLES / "phase6c_cross_set_agreement.csv"
    cross_set.to_csv(out_b, index=False)
    print(
        cross_set.pivot_table(
            index=["method", "k"], columns=["set_a", "set_b"], values="ari"
        ).round(3).to_string()
    )



    focus = cross_method[(cross_method["set"] == "A")]
    print(f"\nwrote {out_a}")
    print(f"wrote {out_b}")


if __name__ == "__main__":
    main()
