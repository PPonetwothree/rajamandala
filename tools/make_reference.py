"""Build the hand-curated reference tables from their source pages.

    python tools/make_reference.py

Writes (committed to the repo, so the build needs no network for them):
    rajamandala/reference/memberships.csv          org, bloc, iso3, joined (year), source
    rajamandala/reference/taiwan_recognition.csv   iso3, from_year, to_year, source

Every row carries the URL it came from. Where a page gives no joining date, `joined` is the
organization's founding year and `date_note` says so.
"""

from __future__ import annotations

import io
import re
import urllib.request
from pathlib import Path

import pandas as pd

REF = Path(__file__).resolve().parents[1] / "rajamandala" / "reference"
UA = {"User-Agent": "rajamandala-research/0.1"}
WP = "https://en.wikipedia.org/wiki/"

# Wikipedia names that differ from World Bank names
NAMES = {
    "Russia": "RUS", "Iran": "IRN", "Laos": "LAO", "Vietnam": "VNM", "Brunei": "BRN", "South Korea": "KOR",
    "North Korea": "PRK", "Turkey": "TUR", "Türkiye": "TUR", "Czech Republic": "CZE", "Czechia": "CZE",
    "Slovakia": "SVK", "Egypt": "EGY", "Kyrgyzstan": "KGZ", "Syria": "SYR", "Venezuela": "VEN",
    "Yemen": "YEM", "Gambia": "GMB", "The Gambia": "GMB", "Bahamas": "BHS", "The Bahamas": "BHS",
    "Congo": "COG", "Republic of the Congo": "COG", "Democratic Republic of the Congo": "COD", "Zaire": "COD",
    "Ivory Coast": "CIV", "Côte d'Ivoire": "CIV", "Cape Verde": "CPV", "Micronesia": "FSM",
    "São Tomé and Príncipe": "STP", "Sao Tome and Principe": "STP", "Saint Lucia": "LCA",
    "Saint Kitts and Nevis": "KNA", "Saint Vincent and the Grenadines": "VCT", "Eswatini": "SWZ",
    "Swaziland": "SWZ", "North Macedonia": "MKD", "Macedonia": "MKD", "Western Samoa": "WSM",
    "Samoa": "WSM", "Taiwan": "TWN", "Hong Kong": "HKG", "Palestine": "PSE", "Kosovo": "XKX",
    "Upper Volta": "BFA", "Burkina Faso": "BFA", "Dahomey": "BEN", "Kampuchea": "KHM", "Burma": "MMR",
    "Ceylon": "LKA", "United States": "USA", "United Kingdom": "GBR", "The United Kingdom": "GBR",
    "Congo-Brazzaville": "COG", "Nauru": "NRU", "Lao PDR": "LAO", "Korea": "KOR", "Republic of Korea": "KOR", "Hungary": "HUN",
}


# entities outside the panel: dissolved before 2000, or not a World Bank economy
NOT_STATES = {"Czechoslovakia", "Holy See (Vatican City)"}


def fetch(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode()


def tables(url: str) -> list[pd.DataFrame]:
    return pd.read_html(io.StringIO(fetch(url)))


def iso3(name: str, wb: dict[str, str]) -> str | None:
    name = re.sub(r"\[.*?\]|\(.*?\)|\*", "", str(name)).strip()
    name = re.sub(r",.*$", "", name).strip() if name not in wb and name not in NAMES else name
    return NAMES.get(name) or wb.get(name)


def year(text) -> int | None:
    m = re.search(r"(1[89]\d\d|20\d\d)", str(text))
    return int(m.group(1)) if m else None


def find_table(ts: list[pd.DataFrame], *cols: str) -> pd.DataFrame:
    for t in ts:
        flat = [" ".join(map(str, c)) if isinstance(c, tuple) else str(c) for c in t.columns]
        if all(any(c in f for f in flat) for c in cols):
            t = t.copy()
            t.columns = flat
            return t
    raise ValueError(f"no table with columns {cols}")


def col(t: pd.DataFrame, prefix: str) -> str:
    return next(c for c in t.columns if c.startswith(prefix) or prefix in c)


def memberships(wb: dict[str, str]) -> pd.DataFrame:
    rows: list[dict] = []

    def add(org, bloc, name, joined, source, note=""):
        code = iso3(name, wb)
        if code is None:
            raise ValueError(f"{org}: cannot map {name!r}")
        rows.append({"org": org, "bloc": bloc, "iso3": code, "joined": joined, "source": source, "date_note": note})

    # SCO: member table with "Member since"
    url = WP + "Shanghai_Cooperation_Organisation"
    t = find_table(tables(url), "Member since")
    for _, r in t.iterrows():
        add("SCO", "china", r[col(t, "Country")], year(r[col(t, "Member since")]), url)

    # RCEP: entry into force per country; Myanmar's is still pending, so it is left out
    url = WP + "Regional_Comprehensive_Economic_Partnership"
    t = find_table(tables(url), "Effective")
    for _, r in t.iterrows():
        y = year(r["Effective"])
        if y:
            add("RCEP", "asean", r["Country"], y, url)  # ASEAN-centred, so not counted as China-led

    # BRICS: dates stated in the article text (no dated table)
    url = WP + "BRICS"
    text = re.sub(r"<[^>]+>", "", fetch(url))
    assert "South Africa joined the organization in September 2010" in text
    assert "attended their first summit as member states in 2024" in text
    assert "Indonesia officially joined in early 2025" in text
    for name in ("Brazil", "Russia", "India", "China"):
        add("BRICS", "china", name, 2009, url, "first BRIC summit, June 2009")
    add("BRICS", "china", "South Africa", 2010, url)
    for name in ("Egypt", "Ethiopia", "Iran", "United Arab Emirates"):
        add("BRICS", "china", name, 2024, url)
    add("BRICS", "china", "Indonesia", 2025, url)

    # AIIB: current members (no joining dates on the page) -> founding year 2016
    url = WP + "Asian_Infrastructure_Investment_Bank"
    t = find_table(tables(url), "Country / Region", "Voting Power")
    for name in t["Country / Region"]:
        code = iso3(name, wb)
        if code:  # skips regional or non-sovereign entries
            rows.append({"org": "AIIB", "bloc": "china", "iso3": code, "joined": 2016, "source": url,
                         "date_note": "current member; joining year not on source, set to founding year 2016"})

    # NATO: accession dates
    url = WP + "Member_states_of_NATO"
    t = find_table(tables(url), "Name", "Accession")
    for _, r in t.iterrows():
        add("NATO", "us", r["Name"], year(r[col(t, "Accession")]), url)

    # Major non-NATO allies: year designated
    url = WP + "Major_non-NATO_ally"
    t = find_table(tables(url), "President", "Country", "Year")
    for _, r in t.iterrows():
        add("MNNA", "us", r["Country"], year(r["Year"]), url)

    out = pd.DataFrame(rows).drop_duplicates(["org", "iso3"]).sort_values(["org", "iso3"])
    return out


def taiwan(wb: dict[str, str]) -> pd.DataFrame:
    """Spells of diplomatic recognition of the Republic of China (Taiwan)."""
    url = WP + "Foreign_relations_of_Taiwan"
    ts = tables(url)
    rows = []
    current = find_table(ts, "State", "UN region", "Relations established")
    for _, r in current.iterrows():
        if r["State"] in NOT_STATES:
            continue
        code = iso3(r["State"], wb)
        established = str(r["Relations established"])
        spans = re.findall(r"(\d{4})\s*[–-]\s*(\d{4})", established)
        for a, b in spans:  # earlier spells, e.g. Saint Lucia 1984-1997
            rows.append({"iso3": code, "from_year": int(a), "to_year": int(b), "source": url})
        last = re.findall(r"\d{4}", established)[-1]
        rows.append({"iso3": code, "from_year": int(last), "to_year": None, "source": url})
    former = find_table(ts, "State", "From", "To")
    for _, r in former.iterrows():
        name = r[col(former, "State")]
        if "defunct" in str(name) or name in NOT_STATES:
            continue
        code = iso3(name, wb)
        if code is None:
            raise ValueError(f"taiwan: cannot map {name!r}")
        rows.append({"iso3": code, "from_year": year(r[col(former, "From")]),
                     "to_year": year(r[col(former, "To")]), "source": url})
    out = pd.DataFrame(rows).dropna(subset=["iso3"])
    out["to_year"] = out["to_year"].astype("Int64")
    return out.drop_duplicates().sort_values(["iso3", "from_year"])


def main() -> None:
    ref = pd.read_csv(REF / "worldbank_countries.csv", keep_default_na=False)
    wb = dict(zip(ref["name"], ref["iso3"]))
    m = memberships(wb)
    m.to_csv(REF / "memberships.csv", index=False)
    print(m.groupby("org").size().to_string())
    t = taiwan(wb)
    t.to_csv(REF / "taiwan_recognition.csv", index=False)
    print(f"taiwan spells: {len(t)}; switches to PRC since 2000:",
          sorted(t.loc[t["to_year"].fillna(0) >= 2000, "iso3"].tolist()))


if __name__ == "__main__":
    main()
