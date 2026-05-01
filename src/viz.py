
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from . import config


def set_style() -> None:

    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "savefig.dpi": 130,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "font.size": 10,
        }
    )


def save_fig(fig, name: str) -> Path:

    path = config.OUT_FIGURES / name
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path
