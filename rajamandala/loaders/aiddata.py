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
    return d.drop(columns=["for_aggregates"]).reset_index(drop=True)
