"""Country-year panels from the curated reference tables (memberships, Taiwan recognition).

The tables are built from their source pages by tools/make_reference.py; every row has a source URL.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REF = Path(__file__).resolve().parent / "reference"
NORTH_AFRICA = {"DZA", "EGY", "LBY", "MAR", "TUN"}
FOCAC_FOUNDED = 2000


def _grid(countries, years) -> pd.DataFrame:
    return pd.MultiIndex.from_product([list(countries), list(years)], names=["iso3", "year"]).to_frame(index=False)


def taiwan_panel(countries, years) -> pd.DataFrame:
    """recognizes_roc = 1 in years a country recognized Taipei (the switch year counts for Beijing)."""
    spells = pd.read_csv(REF / "taiwan_recognition.csv")
    g = _grid(countries, years)
    g["recognizes_roc"] = 0
    for s in spells.itertuples():
        end = s.to_year if pd.notna(s.to_year) else 10_000
        mask = (g["iso3"] == s.iso3) & (g["year"] >= s.from_year) & (g["year"] < end)
        g.loc[mask, "recognizes_roc"] = 1
    g["recognizes_prc"] = 1 - g["recognizes_roc"]
    return g


def membership_panel(countries, years, regions: pd.Series) -> pd.DataFrame:
    """Count of China-led and US-led memberships held in each year, one 0/1 column per organization.

    Only organizations whose bloc is "china" or "us" in memberships.csv are counted; RCEP is kept as a
    column (member_rcep) but is ASEAN-centred, so it counts toward neither.

    FOCAC (Forum on China-Africa Cooperation, founded 2000) is open to every African state with
    diplomatic ties to Beijing, so it is derived from region + Taiwan recognition.
    """
    m = pd.read_csv(REF / "memberships.csv")
    g = _grid(countries, years)
    for org, rows in m.groupby("org"):
        joined = dict(zip(rows["iso3"], rows["joined"]))
        g[f"member_{org.lower()}"] = [int(y >= joined.get(c, 10_000)) for c, y in zip(g["iso3"], g["year"])]

    tw = taiwan_panel(countries, years)
    african = g["iso3"].map(regions).eq("Sub-Saharan Africa") | g["iso3"].isin(NORTH_AFRICA)
    g["member_focac"] = (african & (g["year"] >= FOCAC_FOUNDED) & tw["recognizes_prc"].eq(1)).astype(int)

    china_orgs = [f"member_{o.lower()}" for o in m.loc[m["bloc"] == "china", "org"].unique()] + ["member_focac"]
    us_orgs = [f"member_{o.lower()}" for o in m.loc[m["bloc"] == "us", "org"].unique()]
    g["shared_memberships"] = g[china_orgs].sum(axis=1)
    g["us_memberships"] = g[us_orgs].sum(axis=1)
    return g
