"""Offline tests: code mappings and normalization. Loader tests that need raw data skip without it."""

import pandas as pd
import pytest

from rajamandala.index import build_index, normalize
from rajamandala.loaders import comtrade, unga


def test_comtrade_special_codes():
    codes = pd.Series([842, 699, 251, 757, 490, 586, 156])
    assert list(comtrade.m49_to_iso3(codes)) == ["USA", "IND", "FRA", "CHE", "TWN", "PAK", "CHN"]


def test_rank_normalization_resists_outliers():
    panel = pd.DataFrame(
        {"iso3": list("ABCD"), "year": 2021, "chinese_loans_gdp": [0.0, 0.01, 0.02, 7.6]}
    )
    rank = normalize(panel, "rank")["chinese_loans_gdp"].tolist()
    minmax = normalize(panel, "minmax")["chinese_loans_gdp"].tolist()
    assert rank == pytest.approx([0, 1 / 3, 2 / 3, 1])
    assert rank[0] == 0  # countries with no loans score exactly 0
    assert minmax[2] < 0.1  # one outlier squashes everyone else under min-max


def test_open_registries_excluded():
    panel = pd.DataFrame(
        {"iso3": ["MHL", "KHM"], "year": 2021, "unga_vote_similarity": [0.2, 0.9], "open_registry": [True, False]}
    )
    assert build_index(panel)["iso3"].tolist() == ["KHM"]


@pytest.mark.skipif(not (unga.DIR / "IdealPoints.tab").exists(), reason="raw UN data not downloaded")
def test_cow_mapping():
    m = unga.cow_to_iso3()
    assert m[2] == "USA" and m[710] == "CHN" and m[770] == "PAK" and m[345] == "SRB"
