"""Build the processed datasets from raw sources.

    python -m rajamandala.build            # download anything missing, then build
    python -m rajamandala.build --offline  # build from raw files already on disk

Outputs in data/processed/:
    panel.parquet  one row per country-year, one column per indicator (+ denominators)
    edges.parquet  source, target, layer, year, weight  (the multilayer network)
    index.parquet  per country-year:
        <dimension>          China dimension scores (0-1)
        score                China Influence Index, all available dimensions (0-100)
        china_common         China score on the indicators that have a US counterpart (0-100)
        us_common            US score on those counterpart indicators (0-100)
        relative             china_common - us_common  (-100 to 100; > 0 = closer to China)
        relative_trend       the same without FDI (which starts in 2009), for changes over time
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .dimensions import CHINA_LIKE_FOR_LIKE, DIMENSIONS, US_DIMENSIONS
from .index import build_index
from .loaders import ALL, aiddata, aiddata_gpd, comtrade, gdelt, imf, ndu, sipri, unga, worldbank
from .reference_data import membership_panel, taiwan_panel

OUT = Path(__file__).resolve().parents[1] / "data" / "processed"
YEARS = range(2000, 2025)
ROLLING = 5  # loans, projects, arms: sums over the last 5 years
AIDDATA_LAST_YEAR = 2021
OPEN_REGISTRIES = {"MHL", "LBR", "PAN"}
# Arms shares below this count as zero: a token delivery (e.g. Australia's 0.03% from China) would
# otherwise outrank every country with none, because most countries import no arms from a given power.
MIN_ARMS_SHARE = 0.01
# states that became independent after 2000: no rows before independence
STATE_SINCE = {"TLS": 2002, "MNE": 2006, "XKX": 2008, "SSD": 2011}


def _rolling_by_country(d: pd.DataFrame, col: str, window: int = ROLLING) -> pd.Series:
    """Rolling sum per country; rows must be sorted by iso3, year. Missing years stay missing."""
    out = d.groupby("iso3")[col].transform(lambda s: s.rolling(window, min_periods=1).sum())
    return out.where(d[col].notna())


def aiddata_indicators(projects: pd.DataFrame, countries: pd.Index) -> pd.DataFrame:
    """Loans and infrastructure projects per country-year, as 5-year rolling sums.

    Countries that ever appear in AidData get 0 in years with no project.
    """
    covered = projects["iso3"].unique()
    years = range(min(YEARS), AIDDATA_LAST_YEAR + 1)
    grid = pd.MultiIndex.from_product([covered, years], names=["iso3", "year"]).to_frame(index=False)

    loans = projects[projects["flow_type"] == "Loan"].groupby(["iso3", "year"])["usd_nominal"].sum()
    g = grid.merge(loans.rename("loans_usd").reset_index(), how="left")
    for flag, col in (("infrastructure", "infra_projects"), ("port", "ports_new"), ("telecom", "telecom_new")):
        counts = projects[projects[flag]].groupby(["iso3", "year"]).size().rename(col).reset_index()
        g = g.merge(counts, how="left")
    g = g.fillna(0).sort_values(["iso3", "year"])
    g["loans_usd_5y"] = _rolling_by_country(g, "loans_usd")
    g["bri_projects"] = _rolling_by_country(g, "infra_projects")
    g["port_projects"] = _rolling_by_country(g, "ports_new")
    g["telecom_projects"] = _rolling_by_country(g, "telecom_new")
    return g[g["iso3"].isin(countries)]


def public_diplomacy_indicators(gpd: pd.DataFrame) -> pd.DataFrame:
    """Visits (3-year sums), media deals (5-year sums), students, Confucius Institutes."""
    g = gpd.sort_values(["iso3", "year"]).copy()
    g["political_visits"] = g[["inbound_political_visits", "outbound_political_visits"]].sum(axis=1, min_count=1)
    g["high_level_visits"] = _rolling_by_country(g, "political_visits", window=3)
    g["media_partnerships"] = _rolling_by_country(g, "content_sharing_partnerships")
    return g[["iso3", "year", "high_level_visits", "media_partnerships", "inbound_students_to_china",
              "confucius_institutes"]]


def exercise_indicators(countries: pd.Index) -> pd.DataFrame:
    """Joint exercises with the PLA, 5-year counts (empty until the NDU file is added by hand)."""
    ex = ndu.load()
    if ex.empty:
        return pd.DataFrame(columns=["iso3", "year", "joint_exercises"])
    ref = pd.read_csv(worldbank.REFERENCE, keep_default_na=False)
    names = dict(zip(ref["name"], ref["iso3"])) | aiddata_gpd.NAMES
    ex["iso3"] = ex["country"].map(names)
    unmatched = sorted(set(ex.loc[ex["iso3"].isna(), "country"]))
    if unmatched:
        print("ndu: unmatched partner names:", unmatched)
    ex = ex.dropna(subset=["iso3"]).groupby(["iso3", "year"])["joint_exercises"].sum().rename("ex_new").reset_index()
    first = int(ex["year"].min())
    grid = pd.MultiIndex.from_product([countries, range(first, max(YEARS) + 1)], names=["iso3", "year"]).to_frame(index=False)
    g = grid.merge(ex, how="left").fillna(0).sort_values(["iso3", "year"])
    g["joint_exercises"] = _rolling_by_country(g, "ex_new")
    return g[["iso3", "year", "joint_exercises"]]


def arms_indicators(arms: pd.DataFrame, countries: pd.Index) -> pd.DataFrame:
    """Share of major-arms imports from China and from the US, over 5-year windows.

    A country absent from SIPRI imported no major arms: shares are 0, not missing.
    """
    grid = pd.MultiIndex.from_product([countries, YEARS], names=["iso3", "year"]).to_frame(index=False)
    g = grid.merge(arms, how="left").fillna(0.0).sort_values(["iso3", "year"])
    for c in ("tiv_from_china", "tiv_from_us", "tiv_total"):
        g[f"{c}_5y"] = _rolling_by_country(g, c)
    total = g["tiv_total_5y"].where(g["tiv_total_5y"] > 0)
    for src in ("china", "us"):
        share = (g[f"tiv_from_{src}_5y"] / total).fillna(0.0)
        g[f"arms_imports_{src}_share"] = share.where(share >= MIN_ARMS_SHARE, 0.0)
    return g


def build_panel(offline: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not offline:
        for name, mod in ALL.items():
            print(f"download {name}")
            mod.download()

    wb = worldbank.load()
    trade_cn, trade_us = comtrade.load("china"), comtrade.load("us")
    votes = unga.load(start=min(YEARS))
    projects = aiddata.load()
    arms = sipri.load()
    debt = worldbank.load_debt()
    fdi = imf.load()
    gpd = aiddata_gpd.load()
    tone = gdelt.load()

    countries = pd.Index(sorted(set(wb["iso3"]) - {"CHN"}))
    regions = wb.drop_duplicates("iso3").set_index("iso3")["region"]
    panel = pd.MultiIndex.from_product([countries, YEARS], names=["iso3", "year"]).to_frame(index=False)
    panel = panel[panel["year"] >= panel["iso3"].map(STATE_SINCE).fillna(0)]
    panel = panel.merge(wb, how="left").merge(trade_cn, how="left").merge(trade_us, how="left")
    panel = panel.merge(aiddata_indicators(projects, countries), how="left")
    panel = panel.merge(arms_indicators(arms, countries), how="left")
    panel = panel.merge(membership_panel(countries, YEARS, regions), how="left")
    panel = panel.merge(taiwan_panel(countries, YEARS)[["iso3", "year", "recognizes_prc"]], how="left")
    panel = panel.merge(debt, how="left").merge(fdi, how="left")
    panel = panel.merge(public_diplomacy_indicators(gpd), how="left")
    panel = panel.merge(exercise_indicators(countries), how="left")
    panel = panel.merge(tone[["iso3", "year", "media_tone"]], how="left")

    # AidData covers low- and middle-income countries only. Outside it, Chinese official
    # development finance is ~0, so fill 0 (flagged) within AidData's years.
    panel["aiddata_covered"] = panel["iso3"].isin(projects["iso3"].unique())
    in_years = panel["year"] <= AIDDATA_LAST_YEAR
    for col in ("loans_usd_5y", "bri_projects", "port_projects", "telecom_projects"):
        panel.loc[in_years & ~panel["aiddata_covered"], col] = 0.0
    # Confucius Institutes: the list covers every institute, so a country absent from it has none
    ci_years = panel["year"] >= 2004
    panel.loc[ci_years, "confucius_institutes"] = panel.loc[ci_years, "confucius_institutes"].fillna(0)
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
    panel["imports_from_us_share"] = (panel["us_exports_to"] / panel["merch_imports_usd"]).clip(upper=1)
    panel["exports_to_us_gdp"] = panel["us_imports_from"] / panel["gdp_usd"]
    panel["unga_vote_similarity_us"] = panel["us_vote_agree"]
    panel["chinese_debt_share"] = panel["debt_to_china_usd"] / panel["debt_external_ppg_usd"].where(
        panel["debt_external_ppg_usd"] > 0)
    panel["chinese_fdi_gdp"] = panel["fdi_from_china_usd"] / panel["gdp_usd"]
    panel["us_fdi_gdp"] = panel["fdi_from_us_usd"] / panel["gdp_usd"]
    panel["students_in_china"] = panel["inbound_students_to_china"] / panel["population"] * 1e6
    panel["confucius_per_million"] = panel["confucius_institutes"] / panel["population"] * 1e6

    edges = build_edges(trade_cn, projects, votes, arms)
    return panel, edges


def build_edges(trade: pd.DataFrame, projects: pd.DataFrame, votes: pd.DataFrame, arms: pd.DataFrame) -> pd.DataFrame:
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
    sec = arms.assign(source="CHN", target=arms["iso3"], layer="security", weight=arms["tiv_from_china"])
    sec_us = arms.assign(source="USA", target=arms["iso3"], layer="security", weight=arms["tiv_from_us"])
    v = votes[votes["iso3_a"] < votes["iso3_b"]]  # each undirected pair once
    dip = v.assign(source=v["iso3_a"], target=v["iso3_b"], layer="diplomatic", weight=v["agree"])
    cols = ["source", "target", "layer", "year", "weight"]
    e = pd.concat([econ[cols], fin[cols], infra[cols], sec[cols], sec_us[cols], dip[cols]], ignore_index=True)
    return e[e["weight"] > 0].reset_index(drop=True)


def build_scores(panel: pd.DataFrame) -> pd.DataFrame:
    """China index needs >= 4 of 8 dimensions with data; the like-for-like scores need 3 of 5."""
    china = build_index(panel, spec=DIMENSIONS, min_dims=4)
    china_c = build_index(panel, spec=CHINA_LIKE_FOR_LIKE, min_dims=3)
    us_c = build_index(panel, spec=US_DIMENSIONS, min_dims=3)
    idx = china.merge(china_c[["iso3", "year", "score"]].rename(columns={"score": "china_common"}))
    idx = idx.merge(us_c[["iso3", "year", "score"]].rename(columns={"score": "us_common"}))
    idx["relative"] = idx["china_common"] - idx["us_common"]
    # Trend version: only indicators available in every year (FDI starts in 2009), so changes
    # over time are not driven by a dimension entering the formula.
    trend = [d for d in US_DIMENSIONS if d != "financial"]
    china_t = build_index(panel, spec={d: CHINA_LIKE_FOR_LIKE[d] for d in trend}, min_dims=3)
    us_t = build_index(panel, spec={d: US_DIMENSIONS[d] for d in trend}, min_dims=3)
    t = china_t[["iso3", "year", "score"]].merge(us_t[["iso3", "year", "score"]], on=["iso3", "year"])
    idx = idx.merge(t.assign(relative_trend=t["score_x"] - t["score_y"])[["iso3", "year", "relative_trend"]])
    return idx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use raw files already downloaded")
    args = ap.parse_args()

    panel, edges = build_panel(offline=args.offline)
    OUT.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT / "panel.parquet", index=False)
    edges.to_parquet(OUT / "edges.parquet", index=False)
    idx = build_scores(panel)
    idx.to_parquet(OUT / "index.parquet", index=False)

    print(f"panel {panel.shape}, edges {edges.shape}, index {idx.shape} -> {OUT}")
    print("edges by layer:", edges.groupby("layer").size().to_dict())


if __name__ == "__main__":
    main()
