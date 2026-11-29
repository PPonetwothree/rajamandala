import numpy as np
import pandas as pd

from rajamandala.causal import synth_gap, synth_weights


def test_weights_recover_a_known_mix():
    rng = np.random.default_rng(0)
    donors = rng.normal(size=(12, 4)).cumsum(axis=0)
    true = np.array([0.6, 0.4, 0.0, 0.0])
    w = synth_weights(donors @ true, donors)
    assert np.allclose(w, true, atol=1e-3)
    assert w.min() >= 0 and abs(w.sum() - 1) < 1e-9


def test_gap_shows_a_planted_effect():
    years = range(2000, 2016)
    rng = np.random.default_rng(1)
    d = pd.DataFrame({f"D{i}": np.linspace(0, 1, 16) * (i + 1) + rng.normal(0, 0.01, 16) for i in range(5)}, index=years)
    d["T"] = 0.5 * d["D1"] + 0.5 * d["D3"]
    d.loc[2010:, "T"] += 2.0  # effect of 2 from 2010
    gap, pre, post, w = synth_gap(d, "T", [f"D{i}" for i in range(5)], 2010, range(-8, 0), range(0, 6))
    assert pre < 0.05
    assert abs(gap.loc[0:].mean() - 2.0) < 0.1
    assert post / pre > 20
