"""World Bank World Development Indicators: denominators and controls."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ._http import RAW, fetch

API = "https://api.worldbank.org/v2/country/all/indicator"
DIR = RAW / "worldbank"
REFERENCE = Path(__file__).resolve().parents[1] / "reference" / "worldbank_countries.csv"
INDICATORS = {
    "NY.GDP.MKTP.CD": "gdp_usd",
    "TM.VAL.MRCH.CD.WT": "merch_imports_usd",
    "TX.VAL.MRCH.CD.WT": "merch_exports_usd",
    "SP.POP.TOTL": "population",
}


def download(start: int = 2000, end: int = 2024) -> None:
    for code in INDICATORS:
        url = f"{API}/{code}?format=json&date={start}:{end}&per_page=20000"
        fetch(url, DIR / f"{code}.json")


def load() -> pd.DataFrame:
    """Tidy: iso3, year, one column per indicator. Aggregates (regions, income groups) dropped."""
    frames = []
    for code, name in INDICATORS.items():
        meta, rows = json.loads((DIR / f"{code}.json").read_text())
        df = pd.DataFrame(
            {"iso3": r["countryiso3code"], "year": int(r["date"]), name: r["value"]} for r in rows
        )
        frames.append(df.set_index(["iso3", "year"]))
    d = pd.concat(frames, axis=1).reset_index()
    # the API mixes in ~80 regional and income aggregates; keep the 217 economies
    countries = pd.read_csv(REFERENCE, keep_default_na=False)
    d = d[d["iso3"].isin(countries["iso3"])]
    return d.merge(countries[["iso3", "region", "income"]], how="left").reset_index(drop=True)
