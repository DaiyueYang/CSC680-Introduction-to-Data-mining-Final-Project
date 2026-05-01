
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config


def banner(t: str) -> None:
    print("\n" + "=" * 72)
    print(t)
    print("=" * 72)


def cluster_balance(labels: np.ndarray) -> dict:

    n = len(labels)
    sizes = np.bincount(labels)
    sizes = sizes[sizes > 0]
    props = sizes / n

    entropy = -(props * np.log(props)).sum()
    max_entropy = np.log(len(sizes)) if len(sizes) > 1 else 1.0
    norm_entropy = float(entropy / max_entropy) if max_entropy > 0 else 0.0
    return {
        "min_cluster_pct": float(100 * props.min()),
        "max_cluster_pct": float(100 * props.max()),
        "min_cluster_n": int(sizes.min()),
        "max_cluster_n": int(sizes.max()),
        "balance_entropy": round(norm_entropy, 4),
    }


def main() -> None:
    metrics = pd.read_csv(config.OUT_TABLES / "phase6_metrics_internal.csv")
    labels = pd.read_csv(config.OUT_MODELS / "phase6_all_labels.csv")

    rows = []
    for (s, m, k), g in labels.groupby(["set", "method", "k"]):
        rows.append({"set": s, "method": m, "k": k, **cluster_balance(g["cluster"].to_numpy())})
    bal = pd.DataFrame(rows)
    aug = metrics.merge(bal, on=["set", "method", "k"])
    print(f"augmented table shape: {aug.shape}")


    def _rank(g: pd.DataFrame) -> pd.DataFrame:
        g = g.copy()
        g["rank_silhouette"] = g["silhouette"].rank(ascending=False)
        g["rank_ch"] = g["calinski_harabasz"].rank(ascending=False)
        g["rank_db"] = g["davies_bouldin"].rank(ascending=True)
        g["composite_rank"] = (
            g["rank_silhouette"] + g["rank_ch"] + g["rank_db"]
        ) / 3.0
        return g

    aug = (
        aug.groupby(["set", "method"], group_keys=False)[list(aug.columns)]
        .apply(_rank)
    )


    aug["imbalanced_flag"] = aug["min_cluster_pct"] < 1.0
    aug = aug.sort_values(["set", "method", "k"]).reset_index(drop=True)


    out_aug = config.OUT_TABLES / "phase6b_candidate_analysis.csv"
    aug.to_csv(out_aug, index=False)
    print(f"wrote {out_aug}")



    picks = []
    for (s, m), g in aug.groupby(["set", "method"]):
        ordered = g.sort_values(["composite_rank", "k"]).reset_index(drop=True)
        winner = ordered.iloc[0]
        alt = None
        if winner["imbalanced_flag"]:
            bal_ordered = ordered[~ordered["imbalanced_flag"]]
            if not bal_ordered.empty and (
                bal_ordered.iloc[0]["composite_rank"] - winner["composite_rank"] <= 0.5
            ):
                alt = bal_ordered.iloc[0]
        picks.append({"role": "winner", **winner.to_dict()})
        if alt is not None:
            picks.append({"role": "balanced_alt", **alt.to_dict()})

    picks_df = pd.DataFrame(picks)[
        [
            "role",
            "set",
            "method",
            "k",
            "silhouette",
            "calinski_harabasz",
            "davies_bouldin",
            "min_cluster_pct",
            "max_cluster_pct",
            "balance_entropy",
            "imbalanced_flag",
            "composite_rank",
        ]
    ]
    out_top = config.OUT_TABLES / "phase6b_top_candidates.csv"
    picks_df.to_csv(out_top, index=False)
    print(f"\nwrote {out_top}")


    for (s, m, k), g in labels.groupby(["set", "method", "k"]):
        if k != 3:
            continue
        sizes = g["cluster"].value_counts().sort_index()
        pct = (sizes / sizes.sum() * 100).round(1)
        print(
            f"  set={s}  method={m:7s}  k={k}  "
            f"sizes={sizes.tolist()}  pct={pct.tolist()}"
        )

    for (s, m, k), g in labels.groupby(["set", "method", "k"]):
        if k != 2:
            continue
        sizes = g["cluster"].value_counts().sort_index()
        pct = (sizes / sizes.sum() * 100).round(1)
        print(
            f"  set={s}  method={m:7s}  k={k}  "
            f"sizes={sizes.tolist()}  pct={pct.tolist()}"
        )



if __name__ == "__main__":
    main()
