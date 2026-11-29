"""Synthetic control (Abadie, Diamond and Hainmueller 2010), small and dependency-light.

A treated unit's outcome path before treatment is matched by a weighted average of untreated
"donor" units (weights >= 0, summing to 1). After treatment, the gap between the treated unit and
its synthetic twin estimates the effect. Inference comes from placebos: run the same procedure on
each donor as if it had been treated, and see how unusual the treated unit's gap is.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize


def synth_weights(treated_pre: np.ndarray, donors_pre: np.ndarray) -> np.ndarray:
    """Donor weights minimizing pre-period squared error; w >= 0, sum(w) = 1."""
    j = donors_pre.shape[1]
    if j == 1:
        return np.ones(1)

    def loss(w):
        r = treated_pre - donors_pre @ w
        return r @ r

    def grad(w):
        return -2 * donors_pre.T @ (treated_pre - donors_pre @ w)

    res = minimize(
        loss, np.full(j, 1 / j), jac=grad, method="SLSQP",
        bounds=[(0, 1)] * j, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
        options={"maxiter": 500, "ftol": 1e-10},
    )
    w = np.clip(res.x, 0, None)
    return w / w.sum()


def synth_gap(wide: pd.DataFrame, treated: str, donors: list[str], start: int, pre: range, post: range):
    """Gap (treated - synthetic) by year relative to ``start``, plus pre/post RMSPE and weights.

    ``wide``: rows = years, columns = units, values = outcome.
    """
    pre_years = [start + k for k in pre]
    post_years = [start + k for k in post if start + k in wide.index]
    y_pre = wide.loc[pre_years, treated].to_numpy()
    d_pre = wide.loc[pre_years, donors].to_numpy()
    w = synth_weights(y_pre, d_pre)
    years = pre_years + post_years
    synth = wide.loc[years, donors].to_numpy() @ w
    gap = pd.Series(wide.loc[years, treated].to_numpy() - synth, index=[y - start for y in years])
    pre_gap, post_gap = gap[gap.index < 0], gap[gap.index >= 0]
    rmspe_pre = float(np.sqrt((pre_gap ** 2).mean()))
    rmspe_post = float(np.sqrt((post_gap ** 2).mean())) if len(post_gap) else float("nan")
    return gap, rmspe_pre, rmspe_post, pd.Series(w, index=donors)
