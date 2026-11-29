"""Export the processed data as compact JSON for the static dashboard in web/.

    python -m rajamandala.build --offline   # first, if data/processed is stale
    python tools/export_web.py

Writes web/data/{countries,index,network,findings,meta}.json. The files are committed so that
GitHub Pages can serve the site without running the data pipeline.
"""

from __future__ import annotations

import importlib.util
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pycountry

from rajamandala.dimensions import CHINA_LIKE_FOR_LIKE, DIMENSIONS, US_DIMENSIONS

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "web" / "data"
REF = ROOT / "rajamandala" / "reference" / "worldbank_countries.csv"

DIMS = list(DIMENSIONS)
FIELDS = ["score", *DIMS, "china_common", "us_common", "relative", "relative_trend"]
NETWORK_NEIGHBOURS = 3  # each country's closest voting partners per year


def write(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(obj, separators=(",", ":"), ensure_ascii=False))
    print(f"{path.relative_to(ROOT)}: {path.stat().st_size / 1024:.0f} KB")


def r(x, nd=1):
    return None if pd.isna(x) else round(float(x), nd)


def countries(idx: pd.DataFrame) -> dict:
    ref = pd.read_csv(REF, keep_default_na=False).set_index("iso3")
    out = {}
    for iso3 in sorted(set(idx["iso3"])):
        c = pycountry.countries.get(alpha_3=iso3)
        out[iso3] = {
            "name": c.common_name if c is not None and hasattr(c, "common_name") else (c.name if c else ref.at[iso3, "name"]),
            "region": ref.at[iso3, "region"] if iso3 in ref.index else "",
            "num": c.numeric if c is not None else None,  # matches the world map's feature ids
        }
    return out


def index_table(idx: pd.DataFrame) -> dict:
    """{iso3: {year: [FIELDS...]}}; dimension scores 0-100 like the composite."""
    d = idx.copy()
    for dim in DIMS:
        d[dim] = d[dim] * 100
    out: dict = {}
    for row in d.itertuples(index=False):
        vals = [r(getattr(row, f)) for f in FIELDS]
        if all(v is None for v in vals):
            continue
        out.setdefault(row.iso3, {})[int(row.year)] = vals
    return out


def network(edges: pd.DataFrame, idx: pd.DataFrame) -> dict:
    """UN voting network: for each year, each country linked to its closest voting partners."""
    keep = set(idx["iso3"]) | {"USA", "CHN"}
    dip = edges[(edges["layer"] == "diplomatic") & edges["source"].isin(keep) & edges["target"].isin(keep)]
    both = pd.concat([dip, dip.rename(columns={"source": "target", "target": "source"})])
    top = (both.sort_values("weight", ascending=False)
           .groupby(["year", "source"]).head(NETWORK_NEIGHBOURS))
    import networkx as nx

    out = {}
    for year, g in top.groupby("year"):
        pairs = {}
        for a, b, w in zip(g["source"], g["target"], g["weight"]):
            key = tuple(sorted((a, b)))
            pairs[key] = max(pairs.get(key, 0), w)
        links = [[a, b, round(w, 3)] for (a, b), w in sorted(pairs.items())]
        # layout computed here (fixed seed), so the browser only draws it
        G = nx.Graph()
        G.add_weighted_edges_from(links)
        pos = nx.spring_layout(G, weight="weight", seed=1, iterations=200)
        xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
        nx_, ny_ = (min(xs), max(xs)), (min(ys), max(ys))
        scaled = {n: [round((p[0] - nx_[0]) / (nx_[1] - nx_[0]), 4), round((p[1] - ny_[0]) / (ny_[1] - ny_[0]), 4)]
                  for n, p in sorted(pos.items())}
        out[int(year)] = {"links": links, "pos": scaled}
    return out


def findings(idx: pd.DataFrame, panel: pd.DataFrame) -> dict:
    # China vs US by region over time (trend score: same indicators every year)
    regions = panel[["iso3", "region"]].drop_duplicates("iso3")
    d = idx.merge(regions, how="left").dropna(subset=["relative_trend", "region"])
    d = d[d["iso3"] != "USA"]
    reg = d.groupby(["region", "year"])["relative_trend"].mean().round(1).reset_index()
    by_region = {
        region: {int(y): v for y, v in zip(g["year"], g["relative_trend"])}
        for region, g in reg.groupby("region")
    }
    # same country set as analysis/03_china_vs_us.py: every scored country except the US
    rel = idx[(idx["iso3"] != "USA")].dropna(subset=["relative"])
    share_china = rel.assign(c=rel["relative"] > 0).groupby("year")["c"].mean().round(3)

    # Taiwan switches event study (reuses analysis/04_taiwan_switches.py)
    spec = importlib.util.spec_from_file_location("ts", ROOT / "analysis" / "04_taiwan_switches.py")
    ts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ts)
    switches, e = ts.event_study()
    ev = e.groupby("k")[list(ts.OUTCOMES)].agg(["mean", "count"])
    taiwan = {
        "switches": [[s.iso3, int(s.switch_year)] for s in switches.itertuples()],
        "series": {
            o: {"label": label, "k": [int(k) for k in ev.index],
                "mean": [r(v, 3) for v in ev[(o, "mean")]], "n": [int(v) for v in ev[(o, "count")]]}
            for o, label in ts.OUTCOMES.items()
        },
    }

    # Phase 3: rank intervals (near-equal random weights), Phase 4: voting blocs
    iv = pd.read_csv(ROOT / "analysis" / "results" / "ranking_2021_intervals.csv")
    intervals = {r.iso3: [int(r.rank_p05), int(r.rank_p95)] for r in iv.itertuples()}
    vb = pd.read_csv(ROOT / "analysis" / "results" / "voting_blocs.csv")
    blocs = {int(y): {r.iso3: [round(r.with_china, 2), round(r.with_us, 2)] for r in g.itertuples()}
             for y, g in vb.groupby("year")}
    net = json.loads((ROOT / "analysis" / "results" / "06_network.json").read_text())
    res = ROOT / "analysis" / "results"
    phase5 = {k: json.loads((res / f).read_text()) for k, f in (
        ("iv", "07_iv_loans_votes.json"), ("synth", "08_synthetic_control.json"),
        ("forecast", "09_forecast.json"), ("links", "10_link_prediction.json"),
        ("validation", "11_validation.json"))}

    # Loans and votes: headline estimates, read from the analysis output
    lv = (ROOT / "analysis" / "results" / "01_loans_and_votes.md").read_text()
    return {
        "by_region": by_region,
        "share_closer_to_china": {int(y): v for y, v in share_china.items()},
        "taiwan": taiwan,
        "loans_votes_md": lv,
        "rank_intervals_2021": intervals,
        "blocs": blocs,
        "network": net,
        **phase5,
    }


FLOW_LAYERS = {
    # layer: {power: column (USD or TIV)}
    "trade": {"CHN": ("china_exports_to", "china_imports_from"), "USA": ("us_exports_to", "us_imports_from")},
    "investment": {"CHN": ("fdi_from_china_usd",), "USA": ("fdi_from_us_usd",)},
    "loans": {"CHN": ("loans_usd",)},
    "arms": {"CHN": ("tiv_from_china",), "USA": ("tiv_from_us",)},
}
FLOW_TOP = 40


def flows(panel: pd.DataFrame) -> dict:
    """Top destinations per power, layer and year: {layer: {power: {year: [[iso3, value], ...]}}}."""
    out: dict = {}
    for layer, powers in FLOW_LAYERS.items():
        for power, cols in powers.items():
            v = panel[list(cols)].sum(axis=1, min_count=1)
            d = panel.assign(v=v).dropna(subset=["v"])
            d = d[d["v"] > 0]
            for year, g in d.groupby("year"):
                top = g.nlargest(FLOW_TOP, "v")
                out.setdefault(layer, {}).setdefault(power, {})[int(year)] = [
                    [i, round(float(x), 1)] for i, x in zip(top["iso3"], top["v"])]
    return out


def bloc_flows(snapshots=(2000, 2008, 2016, 2024)) -> dict:
    """Bloc tracker: each country's bloc (China's, the US's, neither) at snapshots, and moves between them."""
    vb = pd.read_csv(ROOT / "analysis" / "results" / "voting_blocs.csv")
    vb["bloc"] = np.where(vb["with_china"] >= 0.5, "china", np.where(vb["with_us"] >= 0.5, "us", "neither"))
    wide = vb[vb["year"].isin(snapshots)].pivot_table(index="iso3", columns="year", values="bloc", aggfunc="first")
    links = []
    for a, b in zip(snapshots, snapshots[1:]):
        both = wide[[a, b]].dropna()
        for (fa, fb), g in both.groupby([a, b]):
            links.append({"from_year": a, "to_year": b, "from": fa, "to": fb, "countries": sorted(g.index)})
    counts = {int(y): wide[y].value_counts().to_dict() for y in snapshots}
    return {"snapshots": list(snapshots), "counts": counts, "links": links}


def api(idx: pd.DataFrame, panel: pd.DataFrame, cdict: dict, find: dict) -> int:
    """Static JSON API: web/api/v1/countries.json and web/api/v1/countries/<ISO3>.json."""
    from rajamandala.dimensions import all_indicators

    base = ROOT / "web" / "api" / "v1"
    (base / "countries").mkdir(parents=True, exist_ok=True)
    inds = [c for c in dict.fromkeys(all_indicators(DIMENSIONS) + all_indicators(US_DIMENSIONS)) if c in panel]
    scores = idx.set_index(["iso3", "year"])
    raw = panel.set_index(["iso3", "year"])[inds]
    listing = []
    for iso3, c in cdict.items():
        years = {}
        for y in range(2000, 2025):
            row = {}
            if (iso3, y) in scores.index:
                s = scores.loc[(iso3, y)]
                row["scores"] = {f: r(s[f], 2) for f in FIELDS}
            if (iso3, y) in raw.index:
                row["indicators"] = {k: r(v, 4) for k, v in raw.loc[(iso3, y)].items() if pd.notna(v)}
            if row:
                years[y] = row
        doc = {
            "iso3": iso3, "name": c["name"], "region": c["region"],
            "rank_interval_2021": find["rank_intervals_2021"].get(iso3),
            "forecast_2027": dict(zip(["now_2024", "forecast", "low", "high"], find["forecast"]["forecast"].get(iso3, []))) or None,
            "voting_bloc_share": {y: v for y, b in find["blocs"].items() if (v := b.get(iso3))},
            "years": years,
        }
        (base / "countries" / f"{iso3}.json").write_text(json.dumps(doc, separators=(",", ":"), ensure_ascii=False))
        listing.append({"iso3": iso3, "name": c["name"], "region": c["region"], "url": f"countries/{iso3}.json"})
    (base / "countries.json").write_text(json.dumps({
        "version": "v1", "generated": date.today().isoformat(), "license": "not yet chosen for the scores (set at release); every source keeps its own terms",
        "fields": {"scores": FIELDS, "indicators": inds}, "countries": listing}, ensure_ascii=False, indent=1))
    return len(listing)


def downloads(idx: pd.DataFrame, panel: pd.DataFrame, cdict: dict) -> None:
    from rajamandala.dimensions import all_indicators

    out = ROOT / "web" / "downloads"
    out.mkdir(parents=True, exist_ok=True)
    names = pd.DataFrame([{"iso3": k, "name": v["name"], "region": v["region"]} for k, v in cdict.items()])
    sc = names.merge(idx, on="iso3").sort_values(["year", "score"], ascending=[True, False])
    sc = sc[["iso3", "name", "region", "year", *FIELDS]]  # score first, then dimensions, then the comparison
    sc.round(3).to_csv(out / "rajamandala_scores_2000_2024.csv", index=False)
    inds = [c for c in dict.fromkeys(all_indicators(DIMENSIONS) + all_indicators(US_DIMENSIONS)) if c in panel]
    ind = names.merge(panel[["iso3", "year", *inds]], on="iso3").sort_values(["iso3", "year"])
    ind.round(5).to_csv(out / "rajamandala_indicators_2000_2024.csv", index=False)


def meta() -> dict:
    def spec_meta(spec):
        return {dim: [{"name": i.name, "description": i.description} for i in inds] for dim, inds in spec.items()}

    return {
        "generated": date.today().isoformat(),
        "fields": FIELDS,
        "dimensions": DIMS,
        "china_spec": spec_meta(DIMENSIONS),
        "us_spec": spec_meta(US_DIMENSIONS),
        "like_for_like": spec_meta(CHINA_LIKE_FOR_LIKE),
    }


def main() -> None:
    idx = pd.read_parquet(PROCESSED / "index.parquet")
    full = pd.read_parquet(PROCESSED / "panel.parquet")
    full = full[~full["open_registry"]]
    panel = full[["iso3", "year", "region"]]
    edges = pd.read_parquet(PROCESSED / "edges.parquet")
    cdict = countries(idx)
    write("countries", cdict)
    write("index", index_table(idx))
    write("network", network(edges, idx))
    find = findings(idx, panel)
    find["bloc_flows"] = bloc_flows()
    write("findings", find)
    write("flows", flows(full))
    write("meta", meta())
    n = api(idx, full, cdict, find)
    downloads(idx, full, cdict)
    print(f"web/api/v1: {n} country files; web/downloads: 2 CSVs")


if __name__ == "__main__":
    main()
