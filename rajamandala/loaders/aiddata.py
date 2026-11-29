"""AidData's Global Chinese Development Finance Dataset, version 3.0 (2000-2021).

One row per Chinese official-sector project: loans and grants, with amounts, sector and status.
We keep the rows AidData recommends for aggregates (no double counting of umbrella deals).
"""

from __future__ import annotations

import zipfile

import pandas as pd

from ._http import RAW, fetch

URL = "https://docs.aiddata.org/ad4/datasets/AidDatas_Global_Chinese_Development_Finance_Dataset_Version_3_0.zip"
INNER = (
    "AidDatas_Global_Chinese_Development_Finance_Dataset_Version_3_0/"
    "AidDatasGlobalChineseDevelopmentFinanceDataset_v3.0.xlsx"
)
DIR = RAW / "aiddata"
COLUMNS = {
    "AidData Record ID": "record_id",
    "Recommended For Aggregates": "for_aggregates",
    "Recipient ISO-3": "iso3",
    "Commitment Year": "year",
    "Status": "status",
    "Flow Type Simplified": "flow_type",
    "Flow Class": "flow_class",
    "Infrastructure": "infrastructure",
    "Sector Name": "sector",
    "Title": "title",
    "Funding Agencies": "funders",
    "Amount (Nominal USD)": "usd_nominal",
    "Amount (Constant USD 2021)": "usd_2021",
}


def download() -> None:
    fetch(URL, DIR / "gcdf3.zip")


def load() -> pd.DataFrame:
    """Projects recommended for aggregates, not cancelled or only pledged."""
    with zipfile.ZipFile(DIR / "gcdf3.zip") as z, z.open(INNER) as f:
        d = pd.read_excel(f, sheet_name="GCDF_3.0", usecols=list(COLUMNS))
    d = d.rename(columns=COLUMNS)
    d = d[(d["for_aggregates"] == "Yes") & ~d["status"].isin(["Cancelled", "Suspended", "Pipeline: Pledge"])]
    d = d[d["iso3"].astype(str).str.len() == 3]  # drop regional / multi-country rows
    d["year"] = d["year"].astype(int)
    d["infrastructure"] = d["infrastructure"].eq("Yes")
    d["port"] = is_port_project(d)
    d["telecom"] = d["sector"].eq("COMMUNICATIONS")
    return d.drop(columns=["for_aggregates"]).reset_index(drop=True)


PORT_WORDS = r"\b(?:port|ports|harbou?r|seaport|container terminal|berths?|wharf|quay)\b"
# capitals and cities named "Port ..." that are not port projects
PORT_CITIES = r"port vila|port moresby|port louis|port-au-prince|port of spain|port harcourt|port-gentil|china harbou?r engineering"


def is_port_project(d: pd.DataFrame) -> pd.Series:
    """Transport-sector projects whose title names a port (a proxy for Chinese-built ports)."""
    title = d["title"].fillna("").str.lower()
    cleaned = title.str.replace(PORT_CITIES, "", regex=True)
    return d["sector"].eq("TRANSPORT AND STORAGE") & cleaned.str.contains(PORT_WORDS, regex=True)
