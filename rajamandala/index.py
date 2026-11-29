"""Build the influence index from a country-year indicator table.

Input: a DataFrame with columns ``iso3``, ``year`` and one column per indicator.
Output: a 0-100 score per country-year, per dimension and overall.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .dimensions import DIMENSIONS, Indicator

Spec = dict[str, list[Indicator]]


def normalize(panel: pd.DataFrame, method: str = "rank", spec: Spec = DIMENSIONS) -> pd.DataFrame:
    """Scale every indicator to 0-1 within each year. Missing values stay missing.

    method="rank" (default): percentile rank, robust to outliers; ties share the lowest rank,
    so countries at 0 (e.g. no Chinese loans) score 0.
    method="minmax": min-max after a log transform for skewed indicators.
    Indicators with scale="raw" (yes/no flags) are used as they are.
    """
    if method not in ("rank", "minmax"):
        raise ValueError(f"unknown normalization: {method}")
    out = panel[["iso3", "year"]].copy()
    for inds in spec.values():
        for ind in inds:
            if ind.name not in panel:
                continue
            col = panel[ind.name].astype(float)
            grouped = col.groupby(panel["year"])
            if ind.scale == "raw":
                scaled = col.clip(0, 1)
            elif method == "rank":
                r = grouped.rank(method="min")
                n = grouped.transform("count")
                scaled = (r - 1) / (n - 1).replace(0, np.nan)
            else:
                if ind.log_transform:
                    col = np.log1p(col.clip(lower=0))
                    grouped = col.groupby(panel["year"])
                lo, hi = grouped.transform("min"), grouped.transform("max")
                scaled = (col - lo) / (hi - lo).replace(0, np.nan)
            if not ind.higher_is_more_influence:
                scaled = 1 - scaled
            out[ind.name] = scaled
    return out


def dimension_scores(normalized: pd.DataFrame, spec: Spec = DIMENSIONS) -> pd.DataFrame:
    """Average the indicators inside each dimension (baseline before factor analysis)."""
    out = normalized[["iso3", "year"]].copy()
    for dim, inds in spec.items():
        cols = [i.name for i in inds if i.name in normalized]
        if cols:
            out[dim] = normalized[cols].mean(axis=1, skipna=True)
    return out


def pca_weights(dims: pd.DataFrame, spec: Spec = DIMENSIONS) -> pd.Series:
    """Data-driven weights: absolute loadings of the first principal component."""
    cols = [c for c in spec if c in dims]
    x = dims[cols].dropna()
    if len(x) < 2:
        return pd.Series(1 / len(cols), index=cols)
    x = (x - x.mean()) / x.std(ddof=0).replace(0, 1)
    _, _, vt = np.linalg.svd(x.to_numpy(), full_matrices=False)
    w = np.abs(vt[0])
    return pd.Series(w / w.sum(), index=cols)


def composite(
    dims: pd.DataFrame, weights: pd.Series | None = None, spec: Spec = DIMENSIONS, min_dims: int = 1
) -> pd.DataFrame:
    """Weighted sum of dimensions, scaled to 0-100. Equal weights by default.

    Rows with fewer than ``min_dims`` dimensions holding data get no score.
    """
    cols = [c for c in spec if c in dims]
    if weights is None:
        weights = pd.Series(1 / len(cols), index=cols)
    weights = weights.reindex(cols).fillna(0)
    vals = dims[cols]
    # renormalize weights per row so a missing dimension doesn't drag the score to 0
    present = vals.notna().astype(float) * weights
    score = (vals.fillna(0) * weights).sum(axis=1) / present.sum(axis=1).replace(0, np.nan)
    score = score.where(vals.notna().sum(axis=1) >= min_dims)
    out = dims[["iso3", "year"]].copy()
    out["score"] = 100 * score
    return out


def monte_carlo_ranks(
    dims: pd.DataFrame, year: int, n: int = 1000, seed: int = 0, spec: Spec = DIMENSIONS, min_dims: int = 1,
    alpha: float = 1.0,
) -> pd.DataFrame:
    """Rank ranges under random Dirichlet(alpha) weights: rank as an interval, not one number.

    alpha=1 lets any weighting happen (one dimension can take most of the weight); larger alpha
    keeps weights closer to equal (alpha=5 keeps each of 8 weights mostly within 0.05-0.25).
    """
    rng = np.random.default_rng(seed)
    cols = [c for c in spec if c in dims and dims[c].notna().any()]
    d = dims[dims["year"] == year].reset_index(drop=True)
    d = d[d[cols].notna().sum(axis=1) >= min_dims].reset_index(drop=True)
    ranks = np.empty((n, len(d)))
    for k in range(n):
        w = pd.Series(rng.dirichlet(np.full(len(cols), alpha)), index=cols)
        s = composite(d, w, spec, min_dims)["score"]
        ranks[k] = s.rank(ascending=False, method="min").to_numpy()
    return pd.DataFrame(
        {
            "iso3": d["iso3"],
            "rank_median": np.median(ranks, axis=0),
            "rank_p05": np.percentile(ranks, 5, axis=0),
            "rank_p95": np.percentile(ranks, 95, axis=0),
        }
    ).sort_values("rank_median", ignore_index=True)


def build_index(
    panel: pd.DataFrame,
    scheme: str = "equal",
    normalization: str = "rank",
    spec: Spec = DIMENSIONS,
    min_dims: int = 1,
) -> pd.DataFrame:
    """End to end: raw indicators -> dimension scores + composite score.

    Rows flagged ``open_registry`` are dropped before scoring so they cannot distort ranks.
    """
    if "open_registry" in panel:
        panel = panel[~panel["open_registry"]]
    dims = dimension_scores(normalize(panel, normalization, spec), spec)
    if scheme == "equal":
        weights = None
    elif scheme == "pca":
        weights = pca_weights(dims, spec)
    else:
        raise ValueError(f"unknown weighting scheme: {scheme}")
    return dims.merge(composite(dims, weights, spec, min_dims), on=["iso3", "year"])
