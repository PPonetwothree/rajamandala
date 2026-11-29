"""NDU Chinese Military Diplomacy Database: PLA combined military exercises by partner country.

MANUAL DOWNLOAD. The file sits behind a browser check that blocks scripts, so download the
Excel workbook by hand from
    https://digitalcommons.ndu.edu/china-strategic-perspectives/19/   (supplementary files)
and save it as data/raw/ndu/ndu_military_diplomacy.xlsx. Terms: copyrighted by NDU; cite
"Center for the Study of Chinese Military Affairs, Chinese Military Diplomacy Database
(Washington, DC: National Defense University)"; do not redistribute the raw file.

Without the file, load() returns an empty table and the joint_exercises indicator stays empty.
The parser looks for a sheet about exercises with a year column and a partner-country column;
check its output the first time the real file is added.
"""

from __future__ import annotations

import pandas as pd

from ._http import RAW

DIR = RAW / "ndu"
FILE = DIR / "ndu_military_diplomacy.xlsx"
EMPTY = pd.DataFrame(columns=["country", "year", "joint_exercises"])


def download() -> None:
    if not FILE.exists():
        print(f"ndu: manual download needed, see rajamandala/loaders/ndu.py (expected {FILE})")


def load() -> pd.DataFrame:
    """Tidy: country (name as in the source), year, joint_exercises (count of exercises that year)."""
    if not FILE.exists():
        return EMPTY.copy()
    book = pd.read_excel(FILE, sheet_name=None)
    sheet = next((df for name, df in book.items() if "exercis" in name.lower()), None)
    if sheet is None:
        raise ValueError(f"ndu: no exercise sheet in {list(book)}")
    cols = {c.lower().strip(): c for c in sheet.columns}
    year = next(cols[c] for c in cols if c.startswith("year"))
    partner = next(cols[c] for c in cols if "countr" in c or "partner" in c)
    d = sheet[[year, partner]].dropna().rename(columns={year: "year", partner: "country"})
    # multi-country exercises list partners separated by commas or semicolons
    d["country"] = d["country"].astype(str).str.split(r"[;,]")
    d = d.explode("country")
    d["country"] = d["country"].str.strip()
    d["year"] = pd.to_numeric(d["year"], errors="coerce")
    d = d.dropna(subset=["year"])
    d["year"] = d["year"].astype(int)
    return d.groupby(["country", "year"]).size().rename("joint_exercises").reset_index()
