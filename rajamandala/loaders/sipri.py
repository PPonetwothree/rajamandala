"""SIPRI Arms Transfers Database: deliveries of major conventional arms, in SIPRI trend-indicator values (TIV).

Uses the public backend behind armstransfers.sipri.org (the same request its "import/export
values" export sends). Three tables, recipients x years, 2000-2024:
deliveries from China, from the US, and from all suppliers (for shares).
"""

from __future__ import annotations

import io
import json
import urllib.request
from pathlib import Path

import pandas as pd

from ._http import RAW, USER_AGENT

API = "https://atbackend.sipri.org/api/p/trades/import-export-csv-str/"
DIR = RAW / "sipri"
SUPPLIERS = {"china": 1150841, "us": 1150764, "all": None}  # SIPRI entity ids
REFERENCE = Path(__file__).resolve().parents[1] / "reference" / "worldbank_countries.csv"

# SIPRI recipient names that differ from World Bank names
NAME_TO_ISO3 = {
    "Bahamas": "BHS", "Bosnia-Herzegovina": "BIH", "Brunei": "BRN", "Cape Verde": "CPV",
    "Congo": "COG", "DR Congo": "COD", "Cote d'Ivoire": "CIV", "Czechia": "CZE", "Egypt": "EGY",
    "Gambia": "GMB", "Iran": "IRN", "Kyrgyzstan": "KGZ", "Laos": "LAO", "Micronesia": "FSM",
    "North Korea": "PRK", "South Korea": "KOR", "Russia": "RUS", "Slovakia": "SVK", "Syria": "SYR",
    "Taiwan": "TWN", "Turkiye": "TUR", "Turkey": "TUR", "United States": "USA", "Venezuela": "VEN",
    "Viet Nam": "VNM", "Yemen": "YEM", "Saint Vincent": "VCT", "Saint Kitts and Nevis": "KNA",
    "Saint Lucia": "LCA", "UAE": "ARE", "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "Timor-Leste": "TLS", "East Timor": "TLS", "Eswatini": "SWZ", "eSwatini": "SWZ", "Swaziland": "SWZ",
    "Macedonia (FYROM)": "MKD", "North Macedonia": "MKD", "Palestine": "PSE", "Somalia": "SOM",
    "Sao Tome and Principe": "STP", "Kosovo": "XKX", "Serbia": "SRB", "Montenegro": "MNE",
    "Myanmar": "MMR", "Moldova": "MDA", "Guinea-Bissau": "GNB", "Libya": "LBY", "Bolivia": "BOL",
    "Tanzania": "TZA", "Equatorial Guinea": "GNQ", "Central African Republic": "CAF",
}


def _query(supplier_id: int | None, start: int, end: int) -> str:
    filters = [{"field": "Year range 1", "oldField": "", "condition": "contains",
                "value1": start, "value2": end, "listData": []}]
    if supplier_id:
        filters.append({"field": "Supplier", "oldField": "", "condition": "contains",
                        "value1": "", "value2": "", "listData": [supplier_id]})
    filters += [
        {"field": "DeliveryType", "oldField": "", "condition": "", "value1": "delivered", "value2": "", "listData": []},
        {"field": "Status", "oldField": "", "condition": "", "value1": "0", "value2": "", "listData": []},
    ]
    req = urllib.request.Request(
        API, data=json.dumps({"filters": filters, "logic": "AND"}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["result"]


def download(start: int = 2000, end: int = 2024) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    for name, sid in SUPPLIERS.items():
        dest = DIR / f"tiv_from_{name}_{start}_{end}.csv"
        if not dest.exists():
            dest.write_text(_query(sid, start, end))


def _name_map() -> dict[str, str]:
    ref = pd.read_csv(REFERENCE, keep_default_na=False)
    m = dict(zip(ref["name"], ref["iso3"]))
    m.update(NAME_TO_ISO3)
    return m


def _parse(text: str) -> pd.DataFrame:
    lines = text.splitlines()
    head = next(i for i, l in enumerate(lines) if l.startswith("Recipient,"))
    d = pd.read_csv(io.StringIO("\n".join(lines[head:])))
    years = [c for c in d.columns if c.isdigit()]
    d = d[["Recipient", *years]].melt(id_vars="Recipient", var_name="year", value_name="tiv")
    d["year"] = d["year"].astype(int)
    d["tiv"] = pd.to_numeric(d["tiv"], errors="coerce").fillna(0.0)
    return d


def load(unmatched: list | None = None) -> pd.DataFrame:
    """Tidy: iso3, year, tiv_from_china, tiv_from_us, tiv_total (millions of TIV)."""
    names = _name_map()
    out = None
    for name in SUPPLIERS:
        path = next(DIR.glob(f"tiv_from_{name}_*.csv"))
        d = _parse(path.read_text())
        d["iso3"] = d["Recipient"].map(names)
        if unmatched is not None:
            unmatched += sorted(set(d.loc[d["iso3"].isna(), "Recipient"]))
        col = "tiv_total" if name == "all" else f"tiv_from_{name}"
        d = d.dropna(subset=["iso3"]).groupby(["iso3", "year"])["tiv"].sum().rename(col).reset_index()
        out = d if out is None else out.merge(d, how="outer")
    return out.fillna(0.0)
