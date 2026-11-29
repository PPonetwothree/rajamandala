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
    out = {}
    for year, g in top.groupby("year"):
        pairs = {}
        for a, b, w in zip(g["source"], g["target"], g["weight"]):
            key = tuple(sorted((a, b)))
            pairs[key] = max(pairs.get(key, 0), w)
        out[int(year)] = [[a, b, round(w, 3)] for (a, b), w in sorted(pairs.items())]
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
    panel = pd.read_parquet(PROCESSED / "panel.parquet", columns=["iso3", "year", "region"])
    edges = pd.read_parquet(PROCESSED / "edges.parquet")
    write("countries", countries(idx))
    write("index", index_table(idx))
    write("network", network(edges, idx))
    write("findings", findings(idx, panel))
    write("meta", meta())


if __name__ == "__main__":
    main()
