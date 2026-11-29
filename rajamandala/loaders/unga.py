"""UN General Assembly voting agreement (Voeten et al., Harvard Dataverse doi:10.7910/DVN/LEJUQZ).

Gives, for every pair of countries and year, the share of votes on which they agreed,
and the distance between their ideal points (a one-dimensional estimate of foreign policy position).
"""

from __future__ import annotations

import pandas as pd

from ._http import RAW, fetch

DATAVERSE = "https://dataverse.harvard.edu/api/access/datafile"
AGREEMENT_FILE_ID = 11837234   # AgreementScores.csv
IDEALPOINTS_FILE_ID = 11824371  # IdealpointsJuly2025 (Stata original)

DIR = RAW / "unga"


def download() -> None:
    fetch(f"{DATAVERSE}/{AGREEMENT_FILE_ID}", DIR / "AgreementScores.csv")
    fetch(f"{DATAVERSE}/{IDEALPOINTS_FILE_ID}?format=original", DIR / "IdealPoints.tab")


def cow_to_iso3() -> dict[int, str]:
    """Correlates of War code -> ISO3, taken from the dataset's own ideal-points file."""
    d = pd.read_stata(DIR / "IdealPoints.tab", columns=["ccode", "iso3c", "year"])
    d = d[d["iso3c"].astype(str).str.len() == 3].sort_values("year")
    mapping = d.groupby("ccode")["iso3c"].last().to_dict()
    mapping[345] = "SRB"  # code 345 is Yugoslavia, then Serbia and Montenegro, then Serbia
    return {int(k): v for k, v in mapping.items()}


def load(start: int = 2000) -> pd.DataFrame:
    """Tidy dyads: iso3_a, iso3_b, year, agree, ideal_distance (both directions present)."""
    d = pd.read_csv(
        DIR / "AgreementScores.csv",
        usecols=["ccode1", "ccode2", "year", "agree", "IdealPointDistance"],
    )
    d = d[d["year"] >= start]
    m = cow_to_iso3()
    d["iso3_a"] = d["ccode1"].map(m)
    d["iso3_b"] = d["ccode2"].map(m)
    d = d.dropna(subset=["iso3_a", "iso3_b"])
    return d.rename(columns={"IdealPointDistance": "ideal_distance"})[
        ["iso3_a", "iso3_b", "year", "agree", "ideal_distance"]
    ].reset_index(drop=True)
