
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.features import SET_A
from src.viz import save_fig, set_style


set_style()


def main() -> None:

    scaled_path = config.DATA_PROCESSED / "features_set_A_scaled.csv"
    df = pd.read_csv(scaled_path)
    X = df[SET_A].to_numpy(dtype=float)
    n = X.shape[0]
    print(f"input: {scaled_path}   X.shape = {X.shape}")


    print("computing Ward linkage ...")
    Z = linkage(X, method="ward", metric="euclidean")
    print(f"linkage shape: {Z.shape}   (n-1 merges, last merge distance = {Z[-1, 2]:.3f})")


    merge_distances = Z[:, 2]
    cut_k2 = (merge_distances[-2] + merge_distances[-1]) / 2
    cut_k3 = (merge_distances[-3] + merge_distances[-2]) / 2
    cut_k4 = (merge_distances[-4] + merge_distances[-3]) / 2
    print(f"cut for k=2: {cut_k2:.3f}")
    print(f"cut for k=3: {cut_k3:.3f}   <-- selected k")
    print(f"cut for k=4: {cut_k4:.3f}")


    fig, ax = plt.subplots(figsize=(13, 6))
    dendrogram(
        Z,
        truncate_mode="lastp",
        p=30,
        leaf_rotation=90,
        leaf_font_size=8,
        show_contracted=True,
        color_threshold=cut_k3,
        above_threshold_color="#94a3b8",
        ax=ax,
    )


    ax.axhline(
        y=cut_k3,
        color="#ef4444",
        linestyle="--",
        linewidth=1.4,
        label=f"k = 3 cut  (distance ≈ {cut_k3:.1f})",
    )
    ax.axhline(
        y=cut_k4,
        color="#10b981",
        linestyle=":",
        linewidth=1.1,
        label=f"k = 4 cut  (distance ≈ {cut_k4:.1f})",
    )

    ax.set_title(
        "Ward dendrogram — Feature Set A (RFM)\n"
        "truncated to the top 30 merges; branch colours show the k = 3 partition",
        fontsize=11,
    )
    ax.set_xlabel("customer sub-trees (leaf counts shown in parentheses)")
    ax.set_ylabel("Ward distance (variance increase per merge)")
    ax.legend(loc="upper right", fontsize=9)

    out = save_fig(fig, "06_dendrogram_setA_ward.png")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
