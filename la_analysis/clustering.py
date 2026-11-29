"""Behavioural profile clustering (k-means on standardised features)."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = ["log_total", "regularity", "breadth_share"]


def profile_clusters(feats: pd.DataFrame, k: int = 3, seed: int = 42):
    """Cluster students. Returns (labels, silhouette score, fitted scaler)."""
    X = pd.DataFrame({
        "log_total": np.log1p(feats["total"]),
        "regularity": feats["regularity"],
        "breadth_share": feats["breadth_share"],
    })[FEATURE_COLS]
    scaler = StandardScaler()
    Z = scaler.fit_transform(X)
    km = KMeans(n_clusters=k, n_init=50, random_state=seed).fit(Z)
    return km.labels_, float(silhouette_score(Z, km.labels_)), scaler
