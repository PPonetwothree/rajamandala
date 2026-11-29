"""Switching recognition from Taipei to Beijing: synthetic controls (Phase 5).

For each country that switched between 2005 and 2022, build a synthetic twin from countries that
recognized Beijing throughout 2000-2024, matched on the outcome's path in the 6 years before the
switch, and follow the gap for the switch year and 5 years after. Inference by placebos: every
donor is treated as if it had switched in the same year.

Outcomes: Chinese official finance, loans and grants (% of GDP, 3-year average); number of
Chinese-financed projects (3-year sum, not inflated by tiny economies); share of imports from
China; UN vote agreement with China. Robustness: the pooled effect with each switcher left out
in turn, and the median switcher, so that no single country carries the result.

    python analysis/08_synthetic_control.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from rajamandala.causal import synth_gap
from rajamandala.loaders import aiddata
from rajamandala.reference_data import taiwan_panel

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
PRE, POST = range(-6, 0), range(0, 6)
DRAWS = 2000
OUTCOMES = {
    "finance_pct_gdp_3y": ("Chinese official finance, loans and grants, % of GDP (3-year average)", 1, "pp of GDP", 2021),
    "projects_3y": ("Chinese-financed projects (3-year sum)", 1, "projects", 2021),
    "imports_from_china_share": ("Share of imports from China", 100, "pp", 2024),
    "china_vote_agree": ("UN vote agreement with China", 1, "", 2024),
}


def load():
    p = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    p = p[~p["open_registry"]].sort_values(["iso3", "year"]).copy()
    # all Chinese official finance (loans, grants, other) and project counts, from AidData
    proj = aiddata.load()
    agg = proj.groupby(["iso3", "year"]).agg(finance_usd=("usd_nominal", "sum"), projects=("record_id", "size")).reset_index()
    p = p.merge(agg, how="left")
    covered = p["aiddata_covered"] & (p["year"] <= 2021)
    for c in ("finance_usd", "projects"):
        p.loc[covered, c] = p.loc[covered, c].fillna(0)
    p["finance_pct_gdp"] = 100 * p["finance_usd"] / p["gdp_usd"]
    g = p.groupby("iso3")
    p["finance_pct_gdp_3y"] = g["finance_pct_gdp"].transform(lambda s: s.rolling(3, min_periods=1).mean())
    p["projects_3y"] = g["projects"].transform(lambda s: s.rolling(3, min_periods=1).sum())
    tw = taiwan_panel(sorted(p["iso3"].unique()), range(2000, 2025))
    always_prc = set(tw.groupby("iso3")["recognizes_roc"].max().loc[lambda s: s == 0].index)
    spells = pd.read_csv(ROOT / "rajamandala" / "reference" / "taiwan_recognition.csv")
    sw = spells[spells["to_year"].between(2005, 2022)].drop_duplicates("iso3", keep="last")
    switches = {r.iso3: int(r.to_year) for r in sw.itertuples() if r.iso3 in set(p["iso3"])}
    donors = sorted(always_prc & set(p.loc[p["aiddata_covered"], "iso3"]))
    return p, switches, donors


def run(p, switches, donors, outcome, last_year, scale):
    wide = p.pivot_table(index="year", columns="iso3", values=outcome).reindex(range(2000, 2025))
    results = {}
    for iso3, start in switches.items():
        if start + POST.start > last_year or start + PRE.start < 2000:
            continue
        window = [start + k for k in PRE] + [start + k for k in POST if start + k <= last_year]
        if iso3 not in wide.columns or wide.loc[window, iso3].isna().any():
            continue
        pool = [d for d in donors if d in wide.columns and not wide.loc[window, d].isna().any()]
        gap, pre, post, w = synth_gap(wide, iso3, pool, start, PRE, POST)
        placebo = []
        for d in pool:
            g, pr, po, _ = synth_gap(wide, d, [x for x in pool if x != d], start, PRE, POST)
            placebo.append((g, po / pr if pr > 0 else np.inf))
        ratio = post / pre if pre > 0 else np.inf
        pval = (1 + sum(r >= ratio for _, r in placebo)) / (1 + len(placebo))
        results[iso3] = {
            "start": start, "gap": gap * scale, "ratio": ratio, "p": pval, "pre_rmspe": pre * scale,
            "top_donors": w.sort_values(ascending=False).head(3),
            "placebo_gaps": [g * scale for g, _ in placebo],
        }
    return results


def pooled(results, rng):
    """Average post-switch gap across switchers, against placebo averages (one placebo per switcher)."""
    def post_mean(g):
        return g[g.index >= 0].mean()

    actual = np.mean([post_mean(r["gap"]) for r in results.values()])
    pre_actual = np.mean([r["gap"][r["gap"].index < 0].mean() for r in results.values()])
    sims = np.array([
        np.mean([post_mean(r["placebo_gaps"][rng.integers(len(r["placebo_gaps"]))]) for r in results.values()])
        for _ in range(DRAWS)
    ])
    p = (1 + np.sum(np.abs(sims) >= abs(actual))) / (1 + DRAWS)
    path = pd.concat([r["gap"] for r in results.values()], axis=1).mean(axis=1)
    return actual, pre_actual, p, path


def robustness(results, rng):
    """Leave each switcher out in turn; and the median switcher's average post gap."""
    loo = {}
    for k in results:
        rest = {c: r for c, r in results.items() if c != k}
        eff, _, p, _ = pooled(rest, rng)
        loo[k] = (eff, p)
    med = float(np.median([r["gap"][r["gap"].index >= 0].mean() for r in results.values()]))
    return loo, med


def main() -> None:
    p, switches, donors = load()
    rng = np.random.default_rng(11)
    lines = [
        "# Switching from Taipei to Beijing: synthetic controls",
        "",
        f"Donor pool: {len(donors)} AidData-covered countries that recognized Beijing throughout 2000-2024. "
        f"Each switcher is matched on the outcome in the {len(PRE)} years before its switch; the gap is "
        "followed for the switch year and 5 years after (fewer where data end). p-values: share of "
        "placebo runs (each donor treated as if it switched that year) with a post/pre fit ratio at "
        "least as large as the switcher's. Pooled p-value: average post-switch gap across switchers "
        f"against {DRAWS} draws of one placebo per switcher.",
        "",
        "Switches: " + ", ".join(f"{k} {v}" for k, v in sorted(switches.items(), key=lambda x: x[1])) + ".",
        "",
    ]
    export = {}
    for outcome, (label, scale, unit, last_year) in OUTCOMES.items():
        res = run(p, switches, donors, outcome, last_year, scale)
        actual, pre_actual, pval, path = pooled(res, rng)
        loo, med = robustness(res, rng)
        worst_k = max(loo, key=lambda k: loo[k][1])
        lo_k = min(loo, key=lambda k: loo[k][0])
        u = f" {unit}" if unit else ""
        fmt = "{:+.1f}" if scale == 100 or unit.startswith("pp of") or unit == "projects" else "{:+.3f}"
        lines += [
            f"## {label}",
            "",
            f"**Average effect after the switch: {fmt.format(actual)}{u}** (pooled placebo p = {pval:.3f}; "
            f"average pre-switch gap {fmt.format(pre_actual)}{u}, {len(res)} switchers).",
            "",
            f"Robustness: median switcher {fmt.format(med)}{u}. Leaving one switcher out at a time, the pooled "
            f"effect ranges from {fmt.format(min(v[0] for v in loo.values()))}{u} (without {lo_k}) to "
            f"{fmt.format(max(v[0] for v in loo.values()))}{u}; the largest p-value is {loo[worst_k][1]:.3f} "
            f"(without {worst_k}).",
            "",
            "| Years from switch | " + " | ".join(str(k) for k in path.index) + " |",
            "| --- | " + " | ".join("---" for _ in path.index) + " |",
            "| Average gap | " + " | ".join(fmt.format(v) for v in path) + " |",
            "",
            "| Switcher | Year | Pre-switch fit (RMSPE) | Average post gap | Placebo p | Main donors |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for iso3, r in sorted(res.items(), key=lambda x: x[1]["start"]):
            g = r["gap"]
            donors_txt = ", ".join(f"{d} {w:.2f}" for d, w in r["top_donors"].items() if w > 0.01)
            lines.append(f"| {iso3} | {r['start']} | {r['pre_rmspe']:.3f} | {fmt.format(g[g.index >= 0].mean())}{u} | "
                         f"{r['p']:.2f} | {donors_txt} |")
        lines.append("")
        export[outcome] = {"label": label, "unit": unit, "effect": round(float(actual), 4), "p": round(float(pval), 4),
                           "k": [int(k) for k in path.index], "gap": [round(float(v), 4) for v in path],
                           "n": len(res), "median": round(med, 4),
                           "loo_min": round(float(min(v[0] for v in loo.values())), 4), "loo_min_without": lo_k,
                           "loo_max_p": round(float(loo[worst_k][1]), 4), "loo_max_p_without": worst_k}
    lines += [
        "Caveats: few switchers, short pre-periods, and switches can coincide with other changes "
        "(a new government, an election). Synthetic controls handle differences that show up in the "
        "pre-switch path, not shocks that arrive with the switch itself.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "08_synthetic_control.md").write_text("\n".join(lines) + "\n")
    (OUT / "08_synthetic_control.json").write_text(json.dumps(export, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
