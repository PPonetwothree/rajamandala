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
    "FI.RES.TOTL.CD": "reserves_usd",  # China's reserves drive the lending instrument (Phase 5)
}


# International Debt Statistics (source 6): public and publicly guaranteed external debt
# stock, owed to China (counterpart 730) and to all creditors (WLD)
IDS_API = "https://api.worldbank.org/v2/sources/6/country/all/series/DT.DOD.DPPG.CD/counterpart-area"
IDS_CREDITORS = {"730": "debt_to_china_usd", "WLD": "debt_external_ppg_usd"}


def download(start: int = 2000, end: int = 2024) -> None:
    for code in INDICATORS:
        url = f"{API}/{code}?format=json&date={start}:{end}&per_page=20000"
        fetch(url, DIR / f"{code}.json")
    years = ";".join(f"YR{y}" for y in range(start, end + 1))
    for creditor in IDS_CREDITORS:
        url = f"{IDS_API}/{creditor}/time/{years}?format=json&per_page=20000"
        fetch(url, DIR / f"ids_DT.DOD.DPPG.CD_{creditor}.json")


def load_debt() -> pd.DataFrame:
    """Tidy: iso3, year, debt_to_china_usd, debt_external_ppg_usd (IDS reporters: ~120 LMICs)."""
    frames = []
    for creditor, name in IDS_CREDITORS.items():
        d = json.loads((DIR / f"ids_DT.DOD.DPPG.CD_{creditor}.json").read_text())
        rows = []
        for r in d["source"]["data"]:
            v = {x["concept"]: x["id"] for x in r["variable"]}
            rows.append({"iso3": v["Country"], "year": int(v["Time"][2:]), name: r["value"]})
        frames.append(pd.DataFrame(rows).set_index(["iso3", "year"]))
    return pd.concat(frames, axis=1).reset_index()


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
