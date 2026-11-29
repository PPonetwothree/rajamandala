"""Build the processed datasets from raw sources.

    python -m rajamandala.build            # download anything missing, then build
    python -m rajamandala.build --offline  # build from raw files already on disk

Outputs in data/processed/:
    panel.parquet  one row per country-year, one column per indicator (+ denominators)
    edges.parquet  source, target, layer, year, weight  (the multilayer network)
    index.parquet  dimension scores and the composite score per country-year
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .index import build_index
from .loaders import ALL, aiddata, comtrade, unga, worldbank

OUT = Path(__file__).resolve().parents[1] / "data" / "processed"
YEARS = range(2000, 2025)
ROLLING = 5  # loans and projects: sum of commitments over the last 5 years
AIDDATA_LAST_YEAR = 2021
OPEN_REGISTRIES = {"MHL", "LBR", "PAN"}


def _rolling_by_country(d: pd.DataFrame, col: str, window: int) -> pd.Series:
    return d.groupby("iso3")[col].transform(lambda s: s.rolling(window, min_periods=1).sum())


def aiddata_indicators(projects: pd.DataFrame, countries: pd.Index) -> pd.DataFrame:
    """Loans and infrastructure projects per country-year, as 5-year rolling sums.

    Countries that ever appear in AidData get 0 in years with no project; countries never in it
    (mostly high-income) stay missing, because AidData only covers low- and middle-income countries.
    """
    covered = projects["iso3"].unique()
    years = range(min(YEARS), AIDDATA_LAST_YEAR + 1)
    grid = pd.MultiIndex.from_product([covered, years], names=["iso3", "year"]).to_frame(index=False)

    loans = projects[projects["flow_type"] == "Loan"].groupby(["iso3", "year"])["usd_nominal"].sum()
    infra = projects[projects["infrastructure"]].groupby(["iso3", "year"]).size()
    g = grid.merge(loans.rename("loans_usd").reset_index(), how="left")
    g = g.merge(infra.rename("infra_projects").reset_index(), how="left").fillna(0).sort_values(["iso3", "year"])
    g["loans_usd_5y"] = _rolling_by_country(g, "loans_usd", ROLLING)
    g["bri_projects"] = _rolling_by_country(g, "infra_projects", ROLLING)
    return g[g["iso3"].isin(countries)]


def build_panel(offline: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not offline:
        for name, mod in ALL.items():
            print(f"download {name}")
            mod.download()

    wb = worldbank.load()
    trade = comtrade.load()
    votes = unga.load(start=min(YEARS))
    projects = aiddata.load()

    countries = pd.Index(sorted(set(wb["iso3"]) - {"CHN"}))
    panel = pd.MultiIndex.from_product([countries, YEARS], names=["iso3", "year"]).to_frame(index=False)
    panel = panel.merge(wb, how="left").merge(trade, how="left")
    panel = panel.merge(aiddata_indicators(projects, countries), how="left")
    # AidData covers low- and middle-income countries only. Outside it, Chinese official
    # development finance is ~0, so fill 0 (flagged) within AidData's years.
    panel["aiddata_covered"] = panel["iso3"].isin(projects["iso3"].unique())
    in_years = panel["year"] <= AIDDATA_LAST_YEAR
    for col in ("loans_usd_5y", "bri_projects"):
        panel.loc[in_years & ~panel["aiddata_covered"], col] = 0.0
    # Open ship registries: Chinese "exports" and "loans" there are mostly ships booked under
    # their flag, not influence. Kept in the data, excluded from rankings.
    panel["open_registry"] = panel["iso3"].isin(OPEN_REGISTRIES)

    for partner, col in (("CHN", "china"), ("USA", "us")):
        v = votes[votes["iso3_a"] == partner].rename(
            columns={"iso3_b": "iso3", "agree": f"{col}_vote_agree", "ideal_distance": f"{col}_ideal_distance"}
        )
        panel = panel.merge(v[["iso3", "year", f"{col}_vote_agree", f"{col}_ideal_distance"]], how="left")

    # --- indicators (names match rajamandala.dimensions) ---
    panel["imports_from_china_share"] = (panel["china_exports_to"] / panel["merch_imports_usd"]).clip(upper=1)
    panel["exports_to_china_gdp"] = panel["china_imports_from"] / panel["gdp_usd"]
    panel["chinese_loans_gdp"] = panel["loans_usd_5y"] / panel["gdp_usd"]
    panel["unga_vote_similarity"] = panel["china_vote_agree"]

    edges = build_edges(trade, projects, votes)
    return panel, edges


def build_edges(trade: pd.DataFrame, projects: pd.DataFrame, votes: pd.DataFrame) -> pd.DataFrame:
    econ = trade.assign(
        source="CHN", target=trade["iso3"], layer="economic",
        weight=trade[["china_exports_to", "china_imports_from"]].sum(axis=1),
    )
    fin = (
        projects[projects["flow_type"] == "Loan"].groupby(["iso3", "year"])["usd_nominal"].sum().reset_index()
        .assign(source="CHN", layer="financial").rename(columns={"iso3": "target", "usd_nominal": "weight"})
    )
    infra = (
        projects[projects["infrastructure"]].groupby(["iso3", "year"]).size().rename("weight").reset_index()
        .assign(source="CHN", layer="infrastructure").rename(columns={"iso3": "target"})
    )
    v = votes[votes["iso3_a"] < votes["iso3_b"]]  # each undirected pair once
    dip = v.assign(source=v["iso3_a"], target=v["iso3_b"], layer="diplomatic", weight=v["agree"])
    cols = ["source", "target", "layer", "year", "weight"]
    e = pd.concat([econ[cols], fin[cols], infra[cols], dip[cols]], ignore_index=True)
    return e[e["weight"] > 0].reset_index(drop=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use raw files already downloaded")
    args = ap.parse_args()

    panel, edges = build_panel(offline=args.offline)
    OUT.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT / "panel.parquet", index=False)
    edges.to_parquet(OUT / "edges.parquet", index=False)

    idx = build_index(panel, scheme="equal")
    idx.to_parquet(OUT / "index.parquet", index=False)

    print(f"panel {panel.shape}, edges {edges.shape}, index {idx.shape} -> {OUT}")
    coverage = panel.groupby("year")[["imports_from_china_share", "chinese_loans_gdp", "unga_vote_similarity"]].count()
    print("countries with data, selected years:\n", coverage.loc[[2000, 2010, 2021, 2024]])


if __name__ == "__main__":
    main()
