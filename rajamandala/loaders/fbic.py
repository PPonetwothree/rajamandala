"""Pardee Center FBIC index (Formal Bilateral Influence Capacity), 1995-2025, for validation only.

Harvard Dataverse doi:10.7910/DVN/SLLEIR (CC0). Directed dyads: `fbic` for (A, B) is A's influence
capacity over B, built from economic, political and security bandwidth and B's dependence on A.
Used to check the China Influence Index against an independent, established measure; it never
feeds the index itself.
"""

from __future__ import annotations

import pandas as pd

from ._http import RAW, fetch

URL = "https://dataverse.harvard.edu/api/access/datafile/14399989?format=original"
DIR = RAW / "fbic"
FILE = DIR / "fbic_1995_2025.csv"


def download() -> None:
    fetch(URL, FILE)


def load(sources: tuple[str, ...] = ("CHN", "USA")) -> pd.DataFrame:
    """Tidy: iso3 (target), year, fbic_<source> and fbic_plus_<source> for each source power."""
    d = pd.read_csv(FILE, usecols=["iso3a", "iso3b", "year", "fbic", "fbic_plus"])
    out = None
    for s in sources:
        x = d[d["iso3a"] == s].rename(columns={"iso3b": "iso3", "fbic": f"fbic_{s.lower()}",
                                               "fbic_plus": f"fbic_plus_{s.lower()}"}).drop(columns="iso3a")
        out = x if out is None else out.merge(x, on=["iso3", "year"], how="outer")
    return out
