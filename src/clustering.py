
from __future__ import annotations

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.mixture import GaussianMixture

from . import config


def fit_kmeans(X: np.ndarray, k: int, seed: int | None = None):

    if seed is None:
        seed = config.RANDOM_SEED
    km = KMeans(
        n_clusters=k,
        init="k-means++",
        n_init=10,
        max_iter=300,
        tol=1e-4,
        algorithm="lloyd",
        random_state=seed,
    )
    km.fit(X)
    return km, km.labels_


def build_ward_linkage(X: np.ndarray) -> np.ndarray:

    return linkage(X, method="ward", metric="euclidean")


def cut_ward_labels(Z: np.ndarray, k: int) -> np.ndarray:

    return fcluster(Z, t=k, criterion="maxclust") - 1


def fit_gmm(X: np.ndarray, k: int, seed: int | None = None):

    if seed is None:
        seed = config.RANDOM_SEED
    gmm = GaussianMixture(
        n_components=k,
        covariance_type="full",
        init_params="kmeans",
        n_init=5,
        max_iter=200,
        tol=1e-3,
        reg_covar=1e-6,
        random_state=seed,
    )
    gmm.fit(X)
    return gmm, gmm.predict(X)


def evaluate_internal(X: np.ndarray, labels: np.ndarray) -> dict[str, float]:

    n_unique = len(np.unique(labels))
    if n_unique < 2 or n_unique >= len(X):
        return {
            "silhouette": float("nan"),
            "calinski_harabasz": float("nan"),
            "davies_bouldin": float("nan"),
        }
    return {
        "silhouette": float(silhouette_score(X, labels, metric="euclidean")),
        "calinski_harabasz": float(calinski_harabasz_score(X, labels)),
        "davies_bouldin": float(davies_bouldin_score(X, labels)),
    }
