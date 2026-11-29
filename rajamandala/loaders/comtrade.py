"""UN Comtrade: China's (and the US's) merchandise trade with every partner, yearly.

Uses the free public preview API (no key; up to 500 rows a call). China is the reporter,
so a partner's imports from China are China's exports to it (mirror data, consistent across countries).
"""

from __future__ import annotations

import json
import time

from pathlib import Path

import pandas as pd

from ._http import RAW, fetch

API = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
CHINA = 156
REPORTERS = {"china": 156, "us": 842}
DIR = RAW / "comtrade"

REFERENCE = Path(__file__).resolve().parents[1] / "reference" / "comtrade_partners.csv"
# Comtrade's own partner table (reference/partnerAreas.json) maps codes to ISO3; one fix:
OVERRIDES = {490: "TWN"}  # "Other Asia, n.e.s." in Chinese reporting is Taiwan


def download(years: range = range(2000, 2025), reporters: tuple[str, ...] = ("china", "us")) -> None:
    for reporter in reporters:
        for year in years:
            for flow in ("X", "M"):
                _download_one(reporter, year, flow)


def _download_one(reporter: str, year: int, flow: str) -> None:
    dest = DIR / f"{reporter}_{flow}_{year}.json"
    if dest.exists():
        return
    url = (
        f"{API}?reporterCode={REPORTERS[reporter]}&period={year}&flowCode={flow}"
        "&cmdCode=TOTAL&partner2Code=0&customsCode=C00&motCode=0"
    )
    fetch(url, dest)
    time.sleep(1.5)  # be polite to the public endpoint


def m49_to_iso3(codes: pd.Series) -> pd.Series:
    """Comtrade partner code -> ISO3. Groups and non-country codes map to missing."""
    ref = pd.read_csv(REFERENCE, keep_default_na=False)
    ref = ref[(ref["is_group"].astype(str) == "False") & (ref["iso3"].str.fullmatch(r"[A-Z]{3}"))]
    mapping = dict(zip(ref["m49"].astype(int), ref["iso3"]))
    mapping.update(OVERRIDES)
    return codes.map(mapping)


def load(reporter: str = "china") -> pd.DataFrame:
    """Tidy: iso3, year, <reporter>_exports_to (USD), <reporter>_imports_from (USD)."""
    frames = []
    for path in sorted(DIR.glob(f"{reporter}_*_*.json")):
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
    wide = wide.rename(columns={"X": f"{reporter}_exports_to", "M": f"{reporter}_imports_from"}).reset_index()
    wide.columns.name = None
    return wide
