"""AidData's China's Global Public Diplomacy Dashboard Dataset, version 3.0.

Country-year measures of Chinese public diplomacy, 1999-2021 (coverage varies by measure):
political visits in both directions, journalist visits, media content-sharing partnerships,
students from each country studying in China, and a list of every Confucius Institute with
the years it opened and closed (used to count active institutes through 2024).
"""

from __future__ import annotations

import zipfile

import pandas as pd

from ._http import RAW, fetch

URL = "https://docs.aiddata.org/ad4/datasets/Chinas_Global_Public_Diplomacy_Dashboard_Dataset_v3.zip"
DIR = RAW / "aiddata_gpd"
PACKET = "China’s Global Public Diplomacy Dashboard Dataset, Version 3.0 - Data Packet/"
REFERENCE = DIR.parents[2] / "rajamandala" / "reference" / "worldbank_countries.csv"

# AidData country names that differ from World Bank names
NAMES = {
    "Bahamas": "BHS", "Brunei": "BRN", "Cape Verde": "CPV", "Congo": "COG", "Republic of the Congo": "COG",
    "Democratic Republic of the Congo": "COD", "Cote d'Ivoire": "CIV", "Côte d'Ivoire": "CIV", "Czech Republic": "CZE",
    "Egypt": "EGY", "Gambia": "GMB", "The Gambia": "GMB", "Iran": "IRN", "Kyrgyzstan": "KGZ", "Laos": "LAO",
    "Micronesia": "FSM", "North Korea": "PRK", "South Korea": "KOR", "Russia": "RUS", "Slovakia": "SVK",
    "Syria": "SYR", "Venezuela": "VEN", "Vietnam": "VNM", "Yemen": "YEM", "Macedonia": "MKD", "North Macedonia": "MKD",
    "Turkey": "TUR", "Swaziland": "SWZ", "Eswatini": "SWZ", "Sao Tome and Principe": "STP", "Timor-Leste": "TLS",
    "East Timor": "TLS", "Saint Lucia": "LCA", "Saint Kitts and Nevis": "KNA", "Saint Vincent and the Grenadines": "VCT",
    "Palestine": "PSE", "Kosovo": "XKX", "Burma": "MMR", "Myanmar": "MMR", "Taiwan": "TWN", "Hong Kong": "HKG",
    # UN-style names used in the Confucius Institute list
    "United States of America": "USA", "United Kingdom of Great Britain and Northern Ireland": "GBR",
    "Republic of Korea": "KOR", "Iran (Islamic Republic of)": "IRN", "Lao People's Democratic Republic": "LAO",
    "United Republic of Tanzania": "TZA", "Bolivia (Plurinational State of)": "BOL",
    "Venezuela (Bolivarian Republic of)": "VEN", "Republic of Moldova": "MDA", "DR Congo": "COD",
    'Cote d"Ivoire': "CIV", "Somalia": "SOM", "Nauru": "NRU", "West Bank and Gaza Strip": "PSE",
    "China, Hong Kong Special Administrative Region": "HKG", "China, Macao Special Administrative Region": "MAC",
    "Macao": "MAC",
}
MEASURES = [
    "inbound_political_visits", "outbound_political_visits", "journalist_visits",
    "content_sharing_partnerships", "inbound_students_to_china",
]


def download() -> None:
    fetch(URL, DIR / "gpd3.zip")


def _iso3(names: pd.Series, unmatched: list | None = None) -> pd.Series:
    ref = pd.read_csv(REFERENCE, keep_default_na=False)
    m = dict(zip(ref["name"], ref["iso3"]))
    m.update(NAMES)
    out = names.map(m)
    if unmatched is not None:
        unmatched += sorted(set(names[out.isna()]))
    return out


def load(unmatched: list | None = None) -> pd.DataFrame:
    """Tidy: iso3, year, the MEASURES columns, confucius_institutes (active that year, 2004-2024)."""
    with zipfile.ZipFile(DIR / "gpd3.zip") as z:
        d = pd.read_excel(z.open(PACKET + "ChinesePublicDiplomacy.xlsx"))
        ci = pd.read_excel(z.open(PACKET + "Confucius-Institutes.xlsx"))
    ci.columns = ci.columns.str.strip()  # the source has "country " with a trailing space
    d["year"] = pd.to_numeric(d["year"], errors="coerce")
    d = d.dropna(subset=["year"])
    d["year"] = d["year"].astype(int)
    d["iso3"] = _iso3(d["receiving_country"], unmatched)
    d = d.dropna(subset=["iso3"])[["iso3", "year", *MEASURES]]

    # Confucius Institutes active in each year: opened <= year < closed
    ci["iso3"] = _iso3(ci["country"].astype(str).str.strip(), unmatched)
    ci["opened"] = pd.to_numeric(ci["year_opened"], errors="coerce")
    ci["closed"] = pd.to_numeric(ci["year_closed"], errors="coerce").fillna(10_000)
    ci = ci.dropna(subset=["iso3", "opened"])
    countries = sorted(set(d["iso3"]) | set(ci["iso3"]))
    grid = pd.MultiIndex.from_product([countries, range(2004, 2025)], names=["iso3", "year"]).to_frame(index=False)
    active = grid.merge(ci[["iso3", "opened", "closed"]], how="left")
    active["on"] = (active["opened"] <= active["year"]) & (active["year"] < active["closed"])
    counts = active.groupby(["iso3", "year"])["on"].sum().rename("confucius_institutes").reset_index()
    return counts.merge(d, how="outer")
