"""The curated reference tables against well-known facts."""

import pandas as pd

from rajamandala.reference_data import membership_panel, taiwan_panel

COUNTRIES = ["PAN", "HND", "SLB", "PRY", "SWZ", "IND", "PAK", "RUS", "EGY", "KEN", "POL", "FIN", "AUS", "IDN"]
YEARS = range(2000, 2025)
REGIONS = pd.Series({"SWZ": "Sub-Saharan Africa", "KEN": "Sub-Saharan Africa", "EGY": "Middle East & North Africa"})


def at(df, iso3, year, col):
    return int(df.loc[(df.iso3 == iso3) & (df.year == year), col].iloc[0])


def test_taiwan_switches():
    t = taiwan_panel(COUNTRIES, YEARS)
    assert at(t, "PAN", 2016, "recognizes_prc") == 0 and at(t, "PAN", 2017, "recognizes_prc") == 1
    assert at(t, "SLB", 2018, "recognizes_prc") == 0 and at(t, "SLB", 2019, "recognizes_prc") == 1
    assert at(t, "HND", 2022, "recognizes_prc") == 0 and at(t, "HND", 2023, "recognizes_prc") == 1
    assert at(t, "PRY", 2024, "recognizes_prc") == 0  # still recognizes Taipei
    assert at(t, "IND", 2010, "recognizes_prc") == 1


def test_memberships():
    m = membership_panel(COUNTRIES, YEARS, REGIONS)
    assert at(m, "IND", 2016, "member_sco") == 0 and at(m, "IND", 2017, "member_sco") == 1
    assert at(m, "RUS", 2001, "member_sco") == 1
    assert at(m, "EGY", 2023, "member_brics") == 0 and at(m, "EGY", 2024, "member_brics") == 1
    assert at(m, "IDN", 2024, "member_brics") == 0
    assert at(m, "AUS", 2022, "member_rcep") == 1
    assert at(m, "POL", 2000, "member_nato") == 1 and at(m, "FIN", 2022, "member_nato") == 0
    assert at(m, "FIN", 2023, "member_nato") == 1
    assert at(m, "PAK", 2005, "member_mnna") == 1


def test_focac_needs_beijing_recognition():
    m = membership_panel(COUNTRIES, YEARS, REGIONS)
    assert at(m, "KEN", 2010, "member_focac") == 1
    assert at(m, "EGY", 2010, "member_focac") == 1
    assert at(m, "SWZ", 2024, "member_focac") == 0  # Eswatini recognizes Taipei
