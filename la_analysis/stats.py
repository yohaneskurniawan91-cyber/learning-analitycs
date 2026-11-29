"""Statistical helpers: rank correlation with CI, partial rank correlation,
Benjamini-Hochberg q-values.

Note: the confidence interval uses the Fisher z approximation. The article
additionally applies a Fieller correction; this module does not implement it.
"""
import numpy as np
import pandas as pd
from scipy import stats


def spearman_ci(x, y, alpha: float = 0.05) -> dict:
    """Spearman rho with a Fisher z confidence interval."""
    m = pd.DataFrame({"x": x, "y": y}).dropna()
    n = len(m)
    rho, p = stats.spearmanr(m["x"], m["y"])
    if n <= 3 or abs(rho) >= 1:
        return {"n": n, "rho": rho, "p": p, "ci_low": np.nan, "ci_high": np.nan}
    z = np.arctanh(rho)
    se = 1 / np.sqrt(n - 3)
    crit = stats.norm.ppf(1 - alpha / 2)
    return {"n": n, "rho": rho, "p": p,
            "ci_low": float(np.tanh(z - crit * se)),
            "ci_high": float(np.tanh(z + crit * se))}


def partial_spearman(x, y, group) -> dict:
    """Rank-based partial correlation of x and y, controlling for group dummies."""
    m = pd.DataFrame({"x": x, "y": y, "g": group}).dropna()
    rx = stats.rankdata(m["x"])
    ry = stats.rankdata(m["y"])
    D = pd.get_dummies(m["g"], drop_first=True).astype(float).values
    X = np.column_stack([np.ones(len(m)), D])
    ex = ry - X @ np.linalg.lstsq(X, ry, rcond=None)[0]
    ez = rx - X @ np.linalg.lstsq(X, rx, rcond=None)[0]
    r = float(np.corrcoef(ez, ex)[0, 1])
    df = len(m) - 2 - D.shape[1]
    t = r * np.sqrt(df / (1 - r * r))
    p = 2 * stats.t.sf(abs(t), df)
    return {"n": len(m), "r": r, "df": df, "p": float(p)}


def bh_qvalues(p_values) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (q-values)."""
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    q = np.empty(m)
    prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, p[i] * m / rank)
        q[i] = prev
    return q
