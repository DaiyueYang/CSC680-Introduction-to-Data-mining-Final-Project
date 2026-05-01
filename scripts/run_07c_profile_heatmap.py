
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.viz import save_fig, set_style


set_style()


GROUP_DIVIDERS: list[int] = [3, 9, 14]


def main() -> None:
    z_path = config.OUT_TABLES / "phase7b_cluster_zscores_F1.csv"
    profile_path = config.OUT_TABLES / "phase7b_cluster_profile_F1.csv"
    if not z_path.exists():
        raise SystemExit(f"missing required input: {z_path}")
    if not profile_path.exists():
        raise SystemExit(f"missing required input: {profile_path}")


    z = pd.read_csv(z_path, index_col=0)
    print(f"z-score matrix: {z.shape}   columns: {list(z.columns)}")


    profile = pd.read_csv(profile_path, index_col=0)
    size_labels: dict[str, str] = {}
    for idx in profile.index:
        if idx == "OVERALL":
            continue
        n = int(profile.loc[idx, "n_customers"])
        pct = float(profile.loc[idx, "pct_customers"])
        size_labels[idx] = f"{idx}\n(n={n:,}, {pct:.1f}%)"
    z = z.rename(columns=size_labels)


    vabs = max(abs(z.values.min()), abs(z.values.max()))
    vlim = max(1.5, round(vabs + 0.2, 1))

    fig, ax = plt.subplots(figsize=(8.5, 9.0))
    sns.heatmap(
        z,
        annot=True,
        fmt="+.2f",
        cmap="RdBu_r",
        center=0,
        vmin=-vlim,
        vmax=+vlim,
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "z-score  (σ from overall mean)"},
        annot_kws={"fontsize": 9},
        ax=ax,
    )


    for y in GROUP_DIVIDERS:
        ax.axhline(y=y, color="black", linewidth=1.2)


    ax.set_title(
        "F1 cluster profile — z-scores vs overall mean\n"
        "Set A · KMeans · k = 3    (red = above average; blue = below average)",
        fontsize=11,
        pad=10,
    )
    ax.set_xlabel("")
    ax.set_ylabel("feature", fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=0, ha="center")
    plt.setp(ax.get_yticklabels(), rotation=0)

    out = save_fig(fig, "07_f1_zscore_heatmap.png")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
