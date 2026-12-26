"""Revision measures at a fixed age, following the OECD's revisions analyses.

McKenzie (2006), OECD Statistics Working Paper 2006/2, defines the measures. Casey and Smyth
(2016), Economic and Social Review 47(1), apply them to Ireland.
"""

import numpy as np


def t_statistic(revisions: np.ndarray) -> float | None:
    """The mean over its Newey-West standard error, or None if every revision is the same.

    Revisions to neighbouring periods move together, so an ordinary t-test would find a bias too
    easily. The lag is the usual rule of thumb, 4(n/100)^(2/9).
    """
    n = len(revisions)
    if np.ptp(revisions) == 0:
        return None
    off = revisions - revisions.mean()
    lags = min(int(4 * (n / 100) ** (2 / 9)), n - 1)
    variance = off @ off / n
    for lag in range(1, lags + 1):
        variance += 2 * (1 - lag / (lags + 1)) * (off[lag:] @ off[:-lag]) / n
    return float(revisions.mean() / np.sqrt(variance / n))


def measures(first: list[float], later: list[float], growth: bool) -> dict:
    """How first values compare with later ones. Values are in period order."""
    first, later = np.array(first), np.array(later)
    revisions = later - first
    size = np.abs(later).sum()
    return {
        "periods": len(revisions),
        "mean_revision": float(revisions.mean()),
        "t_statistic": t_statistic(revisions),
        "mean_absolute_revision": float(np.abs(revisions).mean()),
        "relative_mean_absolute_revision": float(np.abs(revisions).sum() / size) if size else None,
        # Only growth can change sign, so for a level this would always be 1.
        "same_sign": float((np.sign(first) == np.sign(later)).mean()) if growth else None,
    }
