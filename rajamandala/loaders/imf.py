"""IMF Direct Investment Positions (DIP, formerly the Coordinated Direct Investment Survey).

Inward FDI position in each economy held by investors in China, and in the US, 2009-2024.
We prefer the series "derived using counterparty information" (DV_TYPE=SCC): the mirror of
what the investing economy reports, which covers far more countries and measures every country
the same way (like the mirror trade data). China's mirror series starts in 2018, so earlier
years fall back to what the host economy reports (DV_TYPE=O); `fdi_from_<x>_source` says which.
"""

from __future__ import annotations

import urllib.request

import pandas as pd

from ._http import RAW, USER_AGENT

API = "https://api.imf.org/external/sdmx/2.1/data/IMF.STA,DIP"
INDICATOR = "INWD_D_NETLA_FALL_ALL"  # inward, net (liabilities less assets), all instruments
DIR = RAW / "imf"
INVESTORS = {"china": "CHN", "us": "USA"}


def download() -> None:
    """SDMX needs an Accept header for CSV, so this uses urllib directly."""
    DIR.mkdir(parents=True, exist_ok=True)
    for name, code in INVESTORS.items():
        dest = DIR / f"dip_inward_from_{code}.csv"
        if dest.exists():
            continue
        url = f"{API}/.SCC+O.{INDICATOR}.{code}.A?startPeriod=2000"
        req = urllib.request.Request(
            url, headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0", "User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=600) as r:
            dest.write_bytes(r.read())


def load() -> pd.DataFrame:
    """Tidy: iso3, year, fdi_from_<china|us>_usd and _source ("mirror" or "host"); negatives -> 0."""
    out = None
    for name, code in INVESTORS.items():
        d = pd.read_csv(DIR / f"dip_inward_from_{code}.csv", usecols=["COUNTRY", "DV_TYPE", "TIME_PERIOD", "OBS_VALUE"])
        d = d.rename(columns={"COUNTRY": "iso3", "TIME_PERIOD": "year"})
        d["value"] = pd.to_numeric(d["OBS_VALUE"], errors="coerce").clip(lower=0)
        d = d.dropna(subset=["value"])
        wide = d.pivot_table(index=["iso3", "year"], columns="DV_TYPE", values="value", aggfunc="first")
        mirror = wide["SCC"] if "SCC" in wide else pd.Series(index=wide.index, dtype=float)
        host = wide["O"] if "O" in wide else pd.Series(index=wide.index, dtype=float)
        col = f"fdi_from_{name}_usd"
        res = pd.DataFrame({col: mirror.combine_first(host)})
        res[f"fdi_from_{name}_source"] = mirror.notna().map({True: "mirror", False: "host"})
        res = res.reset_index()
        res["year"] = res["year"].astype(int)
        out = res if out is None else out.merge(res, how="outer")
    return out
