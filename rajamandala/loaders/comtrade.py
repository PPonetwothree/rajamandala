"""UN Comtrade: China's merchandise trade with every partner, yearly.

Uses the free public preview API (no key; up to 500 rows a call). China is the reporter,
so a partner's imports from China are China's exports to it (mirror data, consistent across countries).
"""

from __future__ import annotations

import json
import time

import pandas as pd

from ._http import RAW, fetch

API = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
CHINA = 156
DIR = RAW / "comtrade"

# Comtrade's M49-based codes that differ from the standard UN M49 numbers
M49_OVERRIDES = {
    842: "USA", 699: "IND", 251: "FRA", 757: "CHE", 579: "NOR",
    490: "TWN",  # "Other Asia, n.e.s." in Chinese reporting is Taiwan
    711: "ZAF", 381: "ITA", 58: "BEL", 891: "SCG",
}


def download(years: range = range(2000, 2025)) -> None:
    for year in years:
        for flow in ("X", "M"):
            dest = DIR / f"china_{flow}_{year}.json"
            url = (
                f"{API}?reporterCode={CHINA}&period={year}&flowCode={flow}"
                "&cmdCode=TOTAL&partner2Code=0&customsCode=C00&motCode=0"
            )
            if not dest.exists():
                fetch(url, dest)
                time.sleep(1.5)  # be polite to the public endpoint


def m49_to_iso3(codes: pd.Series) -> pd.Series:
    import country_converter as coco

    unique = [int(c) for c in codes.dropna().unique()]
    conv = coco.CountryConverter().convert(unique, src="UNcode", to="ISO3", not_found=None)
    mapping = dict(zip(unique, conv if isinstance(conv, list) else [conv]))
    mapping.update(M49_OVERRIDES)
    return codes.map(mapping)


def load() -> pd.DataFrame:
    """Tidy: iso3, year, china_exports_to (USD), china_imports_from (USD)."""
    frames = []
    for path in sorted(DIR.glob("china_*_*.json")):
        _, flow, year = path.stem.split("_")
        rows = json.loads(path.read_text()).get("data") or []
        df = pd.DataFrame(rows)
        if df.empty:
            continue
        df = df[df["partnerCode"] != 0][["partnerCode", "primaryValue"]]
        df["year"], df["flow"] = int(year), flow
        frames.append(df)
    d = pd.concat(frames, ignore_index=True)
    d["iso3"] = m49_to_iso3(d["partnerCode"])
    d = d.dropna(subset=["iso3"])
    d = d[d["iso3"].str.len() == 3]
    wide = d.pivot_table(index=["iso3", "year"], columns="flow", values="primaryValue", aggfunc="sum")
    wide = wide.rename(columns={"X": "china_exports_to", "M": "china_imports_from"}).reset_index()
    wide.columns.name = None
    return wide
