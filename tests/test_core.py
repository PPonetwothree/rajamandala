import numpy as np
import pandas as pd
import pytest

from rajamandala.dimensions import all_indicators
from rajamandala.index import build_index, monte_carlo_ranks, dimension_scores, normalize
from rajamandala.network import build_layers, centralities, communities, flatten, layer_overlap


@pytest.fixture
def panel():
    rng = np.random.default_rng(1)
    countries = ["PAK", "KHM", "KEN", "LKA", "AUS", "BRA"]
    rows = []
    for year in (2020, 2021):
        for i, c in enumerate(countries):
            row = {"iso3": c, "year": year}
            for ind in all_indicators():
                # PAK most influenced, BRA least, plus noise
                row[ind] = (len(countries) - i) * 10 + rng.normal(0, 1)
            rows.append(row)
    return pd.DataFrame(rows)


def test_normalize_is_0_to_1(panel):
    n = normalize(panel)
    vals = n[all_indicators()].to_numpy()
    assert np.nanmin(vals) >= 0 and np.nanmax(vals) <= 1


@pytest.mark.parametrize("scheme", ["equal", "pca"])
def test_index_orders_countries(panel, scheme):
    idx = build_index(panel, scheme)
    top = idx[idx.year == 2021].sort_values("score", ascending=False)
    assert top.iloc[0].iso3 == "PAK"
    assert top.iloc[-1].iso3 == "BRA"
    assert idx["score"].between(0, 100).all()


def test_missing_dimension_does_not_zero_score(panel):
    panel.loc[panel.iso3 == "PAK", ["joint_exercises", "arms_imports_china_share"]] = np.nan
    idx = build_index(panel)
    assert idx.loc[idx.iso3 == "PAK", "score"].min() > 50


def test_monte_carlo_ranks(panel):
    r = monte_carlo_ranks(dimension_scores(normalize(panel)), 2021, n=200)
    assert r.iloc[0].iso3 == "PAK"
    assert (r.rank_p05 <= r.rank_p95).all()


@pytest.fixture
def edges():
    return pd.DataFrame(
        [
            ("CHN", "PAK", "financial", 2021, 30.0),
            ("CHN", "KEN", "financial", 2021, 10.0),
            ("CHN", "PAK", "diplomatic", 2021, 0.9),
            ("CHN", "KHM", "diplomatic", 2021, 0.95),
            ("PAK", "KHM", "diplomatic", 2021, 0.8),
            ("USA", "AUS", "diplomatic", 2021, 0.9),
        ],
        columns=["source", "target", "layer", "year", "weight"],
    )


def test_network(edges):
    layers = build_layers(edges, 2021)
    assert set(layers) == {"financial", "diplomatic"}
    g = flatten(layers)
    c = centralities(g).set_index("node")
    assert c.strength.idxmax() == "CHN"
    blocs = communities(g)
    assert blocs["CHN"] == blocs["PAK"] != blocs["USA"]
    assert layer_overlap(layers["financial"], layers["diplomatic"]) == pytest.approx(1 / 5)


def test_min_dims_blanks_thin_rows():
    import pandas as pd
    from rajamandala.index import composite

    dims = pd.DataFrame({"iso3": ["A", "B"], "year": 2021, "economic": [0.5, 0.5], "security": [0.5, None]})
    out = composite(dims, min_dims=2)
    assert out["score"].notna().tolist() == [True, False]


def test_backbone_and_rand_index():
    from rajamandala.network import adjusted_rand, top_k_backbone

    pairs = pd.DataFrame({"source": ["A", "A", "B", "C"], "target": ["B", "C", "C", "D"], "weight": [0.9, 0.2, 0.8, 0.7]})
    g = top_k_backbone(pairs, k=1)
    # each node keeps its single closest partner: A-B, B-A, C-B (0.8 > 0.7), D-C
    assert set(map(frozenset, g.edges())) == {frozenset("AB"), frozenset("BC"), frozenset("CD")}
    assert adjusted_rand({"a": 1, "b": 1, "c": 2}, {"a": 5, "b": 5, "c": 9}) == pytest.approx(1.0)
    assert adjusted_rand({"a": 1, "b": 1, "c": 2, "d": 2}, {"a": 1, "b": 2, "c": 1, "d": 2}) < 0.1
