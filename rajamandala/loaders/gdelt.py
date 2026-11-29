"""GDELT DOC 2.0 API: tone of a country's own news coverage that mentions China, 2017-2024.

For each country and year, one request for the daily average tone of articles from outlets
based in that country that mention "china" (GDELT machine-translates 65 languages). Tone runs
roughly -10 (very negative) to +10; most coverage sits between -5 and +2. Coverage starts in 2017.

One year per request: longer spans take over a minute and the connection drops. With the
API's limit of one request every 5 seconds, each year takes about 70 minutes for all countries,
so by default only the latest year is fetched; pass more years to extend. Downloads resume.

Not part of the default build download: GDELT answers 429 (rate limited) to busy shared IPs,
including the cloud environment this project was built in. Run it from a machine with its own
IP:  python -c "from rajamandala.loaders import gdelt; gdelt.download()"
Until then the media_tone indicator stays empty.
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from ._http import RAW, USER_AGENT

API = "https://api.gdeltproject.org/api/v2/doc/doc"
DIR = RAW / "gdelt"
REFERENCE = Path(__file__).resolve().parents[1] / "reference" / "worldbank_countries.csv"
DEFAULT_YEARS = (2024,)
PAUSE = 6.0

# GDELT's sourcecountry names (spaces removed) where they differ from simplified World Bank names
SOURCE_NAMES = {
    "USA": "unitedstates", "GBR": "unitedkingdom", "RUS": "russia", "KOR": "southkorea", "PRK": "northkorea",
    "IRN": "iran", "EGY": "egypt", "VEN": "venezuela", "YEM": "yemen", "SYR": "syria", "LAO": "laos",
    "VNM": "vietnam", "COD": "democraticrepublicofthecongo", "COG": "republicofthecongo", "CIV": "cotedivoire",
    "GMB": "gambia", "BHS": "bahamas", "KGZ": "kyrgyzstan", "SVK": "slovakia", "CZE": "czechrepublic",
    "TUR": "turkey", "MKD": "macedonia", "FSM": "micronesia", "HKG": "hongkong", "MAC": "macau",
    "PSE": "westbank", "STP": "saotomeandprincipe", "TLS": "easttimor", "CPV": "capeverde", "SWZ": "swaziland",
    "MMR": "burma", "BRN": "brunei", "KNA": "saintkittsandnevis", "LCA": "saintlucia",
    "VCT": "saintvincentandthegrenadines", "XKX": "kosovo", "MDA": "moldova", "NRU": "nauru",
}


def query_name(iso3: str, wb_name: str) -> str:
    if iso3 in SOURCE_NAMES:
        return SOURCE_NAMES[iso3]
    name = re.sub(r",.*$", "", wb_name)  # "Egypt, Arab Rep." -> "Egypt"
    return re.sub(r"[^a-z]", "", name.lower())


def _get(url: str) -> dict | None:
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read().decode()
            return json.loads(body) if body.strip().startswith("{") else {"timeline": []}
        except (OSError, json.JSONDecodeError):
            time.sleep(PAUSE * (attempt + 2))
    return None


def download(years: tuple[int, ...] = DEFAULT_YEARS) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    ref = pd.read_csv(REFERENCE, keep_default_na=False)
    for year in years:
        for iso3, name in zip(ref["iso3"], ref["name"]):
            dest = DIR / f"{iso3}_{year}.json"
            if iso3 == "CHN" or dest.exists():
                continue
            params = {
                "query": f"china sourcecountry:{query_name(iso3, name)}", "mode": "timelinetone",
                "format": "json", "startdatetime": f"{year}0101000000", "enddatetime": f"{year}1231235959",
            }
            data = _get(f"{API}?{urllib.parse.urlencode(params)}")
            if data is not None:
                dest.write_text(json.dumps(data))
            time.sleep(PAUSE)


def load() -> pd.DataFrame:
    """Tidy: iso3, year, media_tone (mean of daily tone), media_days (days with coverage)."""
    rows = []
    for path in DIR.glob("*_*.json"):
        iso3 = path.stem.split("_")[0]
        d = json.loads(path.read_text())
        series = (d.get("timeline") or [{}])[0].get("data") or []
        for p in series:
            rows.append({"iso3": iso3, "date": p["date"], "tone": p["value"]})
    if not rows:
        return pd.DataFrame(columns=["iso3", "year", "media_tone", "media_days"])
    df = pd.DataFrame(rows)
    df["year"] = df["date"].str[:4].astype(int)
    df = df[df["tone"] != 0]  # GDELT reports 0 for days with no matching articles
    out = df.groupby(["iso3", "year"])["tone"].agg(media_tone="mean", media_days="count").reset_index()
    return out[out["media_days"] >= 60]  # need at least ~2 months of coverage days
