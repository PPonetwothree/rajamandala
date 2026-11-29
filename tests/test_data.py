"""Checks on the built datasets (data/processed). Skipped when the data has not been built,
as in CI, which has no raw downloads; run `python -m rajamandala.build` first to include them.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from rajamandala.build import AIDDATA_LAST_YEAR, OPEN_REGISTRIES, STATE_SINCE
from rajamandala.dimensions import DIMENSIONS, US_DIMENSIONS, all_indicators

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
pytestmark = pytest.mark.skipif(not (PROCESSED / "panel.parquet").exists(), reason="data not built")


@pytest.fixture(scope="module")
def panel():
    return pd.read_parquet(PROCESSED / "panel.parquet")


@pytest.fixture(scope="module")
def idx():
    return pd.read_parquet(PROCESSED / "index.parquet")


@pytest.fixture(scope="module")
def edges():
    return pd.read_parquet(PROCESSED / "edges.parquet")


def at(df, iso3, year, col):
    return df.loc[(df["iso3"] == iso3) & (df["year"] == year), col].iloc[0]


# ---------- structure ----------

def test_one_row_per_country_year(panel, idx):
    assert not panel.duplicated(["iso3", "year"]).any()
    assert not idx.duplicated(["iso3", "year"]).any()


def test_years_and_country_codes(panel):
    assert panel["year"].between(2000, 2024).all()
    assert panel["iso3"].str.fullmatch(r"[A-Z]{3}").all()
    assert "CHN" not in set(panel["iso3"])  # China is the centre, not a scored country


def test_no_rows_before_independence(panel):
    for iso3, since in STATE_SINCE.items():
        assert panel.loc[panel["iso3"] == iso3, "year"].min() >= since


# ---------- value ranges ----------

SHARES = [
    "imports_from_china_share", "imports_from_us_share", "arms_imports_china_share", "arms_imports_us_share",
    "chinese_debt_share", "unga_vote_similarity", "unga_vote_similarity_us", "recognizes_prc",
]
NON_NEGATIVE = [
    "exports_to_china_gdp", "exports_to_us_gdp", "chinese_loans_gdp", "chinese_fdi_gdp", "us_fdi_gdp",
    "bri_projects", "port_projects", "telecom_projects", "high_level_visits", "shared_memberships",
    "us_memberships", "confucius_per_million", "students_in_china", "media_partnerships",
]


@pytest.mark.parametrize("col", SHARES)
def test_shares_between_0_and_1(panel, col):
    v = panel[col].dropna()
    assert len(v) > 0 and v.between(0, 1 + 1e-9).all(), v.describe()


@pytest.mark.parametrize("col", NON_NEGATIVE)
def test_counts_and_ratios_non_negative(panel, col):
    v = panel[col].dropna()
    assert len(v) > 0 and (v >= 0).all()
    assert np.isfinite(v).all()


def test_scores_in_range(idx):
    for col in ["score", "china_common", "us_common"]:
        assert idx[col].dropna().between(0, 100).all()
    for col in ["relative", "relative_trend"]:
        assert idx[col].dropna().between(-100, 100).all()
    for dim in DIMENSIONS:
        assert idx[dim].dropna().between(0, 1).all()


# ---------- coverage ----------

@pytest.mark.parametrize("col, year, minimum", [
    ("imports_from_china_share", 2024, 180), ("unga_vote_similarity", 2024, 180),
    ("chinese_loans_gdp", AIDDATA_LAST_YEAR, 180), ("chinese_debt_share", 2023, 90),
    ("chinese_fdi_gdp", 2022, 150), ("us_fdi_gdp", 2022, 140), ("arms_imports_china_share", 2024, 200),
    ("high_level_visits", 2015, 180), ("confucius_per_million", 2024, 180),
])
def test_minimum_coverage(panel, col, year, minimum):
    assert panel.loc[panel["year"] == year, col].notna().sum() >= minimum


def test_every_indicator_present_somewhere(panel):
    expected_empty = {"joint_exercises", "media_tone"}  # manual / opt-in sources
    for name in all_indicators(DIMENSIONS) + all_indicators(US_DIMENSIONS):
        if name in expected_empty:
            continue
        assert name in panel and panel[name].notna().any(), name


def test_scored_countries(idx):
    assert idx.loc[idx["year"] == 2021, "score"].notna().sum() >= 190
    assert idx.loc[idx["year"] == 2024, "relative"].notna().sum() >= 190
    assert not set(OPEN_REGISTRIES) & set(idx["iso3"])


# ---------- known facts ----------

def test_known_facts(panel):
    assert at(panel, "PAK", 2021, "arms_imports_china_share") > 0.5  # Pakistan buys mostly Chinese arms
    assert at(panel, "SAU", 2021, "arms_imports_us_share") > 0.5  # Saudi Arabia buys mostly US arms
    assert at(panel, "PAN", 2016, "recognizes_prc") == 0 and at(panel, "PAN", 2017, "recognizes_prc") == 1
    assert at(panel, "IND", 2017, "member_sco") == 1 and at(panel, "IND", 2016, "member_sco") == 0
    assert at(panel, "LAO", 2023, "chinese_debt_share") > 0.4  # roughly half of Laos's public external debt
    assert at(panel, "USA", 2017, "confucius_institutes") > at(panel, "USA", 2024, "confucius_institutes")


def test_known_orderings(idx):
    y = idx[idx["year"] == 2021].set_index("iso3")["score"]
    assert y["PAK"] > y["IND"] > y["USA"]
    r = idx[idx["year"] == 2024].set_index("iso3")["relative"]
    assert r["RUS"] > 0 > r["GBR"]  # Russia leans to China, the UK to the US


def test_votes_symmetric(edges):
    """UN vote agreement is symmetric, so each pair appears once in the diplomatic layer."""
    d = edges[edges["layer"] == "diplomatic"]
    pairs = d[["source", "target", "year"]]
    assert not pairs.duplicated().any()
    assert (d["source"] < d["target"]).all()


# ---------- outputs agree with each other ----------

def test_dashboard_headline_matches_analysis(idx):
    data = ROOT / "web" / "data" / "findings.json"
    if not data.exists():
        pytest.skip("dashboard data not exported")
    shown = json.loads(data.read_text())["share_closer_to_china"]["2024"]
    rel = idx[(idx["year"] == 2024) & (idx["iso3"] != "USA")]["relative"].dropna()
    assert shown == pytest.approx((rel > 0).mean(), abs=0.001)


def test_dashboard_has_phase5_results():
    data = ROOT / "web" / "data" / "findings.json"
    if not data.exists():
        pytest.skip("dashboard data not exported")
    f = json.loads(data.read_text())
    for key in ("iv", "synth", "forecast", "links"):
        assert key in f, key
    assert f["iv"]["first_stage_f"] > 10
    assert set(f["synth"]) == {"finance_pct_gdp_3y", "projects_3y", "imports_from_china_share", "china_vote_agree"}


def test_validation_against_fbic():
    v = ROOT / "analysis" / "results" / "11_validation.json"
    if not v.exists():
        pytest.skip("validation not run")
    r = json.loads(v.read_text())
    assert r["fbic_level"]["2024"] > 0.6  # converges with the independent FBIC index
    assert r["accession_auc"] > 0.6


def test_static_api_and_downloads_match_export():
    web = ROOT / "web"
    if not (web / "api" / "v1" / "countries.json").exists():
        pytest.skip("dashboard data not exported")
    listing = json.loads((web / "api" / "v1" / "countries.json").read_text())["countries"]
    countries = json.loads((web / "data" / "countries.json").read_text())
    assert {c["iso3"] for c in listing} == set(countries)
    assert all((web / "api" / "v1" / c["url"]).exists() for c in listing)
    scores = pd.read_csv(web / "downloads" / "rajamandala_scores_2000_2024.csv")
    assert list(scores.columns[:5]) == ["iso3", "name", "region", "year", "score"]
    assert not scores.duplicated(["iso3", "year"]).any()
