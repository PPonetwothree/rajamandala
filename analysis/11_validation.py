"""Validation (Phase 6): does the index agree with an independent measure, and does it predict?

1. Convergent validity: rank correlation with the Pardee Center's FBIC index (China's influence
   capacity over each country; Harvard Dataverse doi:10.7910/DVN/SLLEIR), by year, in levels and in
   changes over time; the same for China-minus-US. FBIC uses some of the same kinds of data (trade,
   arms, diplomatic ties, memberships) from partly different sources and with a different method, so
   agreement is expected but should not be perfect.
2. Predictive validity on events outside the index's own inputs at the time:
   a. switching recognition from Taipei to Beijing within 3 years, among countries recognizing Taipei;
   b. joining SCO or BRICS in 2016-2025, among non-members in 2015.
   For each, the index is rebuilt without the indicator that would give the answer away.

    python analysis/11_validation.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from rajamandala.dimensions import DIMENSIONS
from rajamandala.index import build_index
from rajamandala.loaders import fbic

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
rng = np.random.default_rng(3)


def spearman(a, b):
    m = pd.concat([a, b], axis=1).dropna()
    return m.iloc[:, 0].corr(m.iloc[:, 1], method="spearman"), len(m)


def perm_auc(y, s, n=5000):
    """AUC with a one-sided permutation p-value (is the score better than chance?)."""
    auc = roc_auc_score(y, s)
    sims = np.array([roc_auc_score(rng.permutation(y), s) for _ in range(n)])
    return auc, (1 + np.sum(sims >= auc)) / (1 + n)


def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def without(names):
    spec = {k: [i for i in v if i.name not in names] for k, v in DIMENSIONS.items()}
    return {k: v for k, v in spec.items() if v}


def main() -> None:
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    f = fbic.load()
    f["fbic_rel"] = f["fbic_chn"] - f["fbic_usa"]
    d = idx.merge(f, on=["iso3", "year"], how="left")
    d = d[d["iso3"] != "USA"]

    # ---- 1. convergent validity ----
    years = [2000, 2005, 2010, 2015, 2020, 2024]
    level = []
    for y in years:
        x = d[d["year"] == y]
        r1, n1 = spearman(x["score"], x["fbic_chn"])
        r2, _ = spearman(x["score"], x["fbic_plus_chn"])
        r3, n3 = spearman(x["relative"], x["fbic_rel"])
        level.append((y, r1, r2, n1, r3, n3))
    x21 = d[d["year"] == 2021].dropna(subset=["score", "fbic_chn"])
    top_ours = set(x21.nlargest(20, "score")["iso3"])
    top_fbic = set(x21.nlargest(20, "fbic_chn")["iso3"])
    overlap = sorted(top_ours & top_fbic)
    only_ours = sorted(top_ours - top_fbic)
    only_fbic = sorted(top_fbic - top_ours)
    # changes over time: does a country's movement in our index match its movement in FBIC?
    w = d.pivot_table(index="iso3", columns="year", values=["score", "fbic_chn", "relative_trend", "fbic_rel"])
    chg_score, n_chg = spearman(w[("score", 2021)] - w[("score", 2010)], w[("fbic_chn", 2021)] - w[("fbic_chn", 2010)])
    chg_rel, n_rel = spearman(w[("relative_trend", 2024)] - w[("relative_trend", 2010)],
                              w[("fbic_rel", 2024)] - w[("fbic_rel", 2010)])
    # biggest disagreements in 2021: rank gaps
    x21 = x21.assign(r_ours=x21["score"].rank(ascending=False), r_fbic=x21["fbic_chn"].rank(ascending=False))
    x21["gap"] = x21["r_ours"] - x21["r_fbic"]
    higher_ours = x21.nsmallest(6, "gap")[["iso3", "r_ours", "r_fbic"]]
    higher_fbic = x21.nlargest(6, "gap")[["iso3", "r_ours", "r_fbic"]]

    # ---- 2a. predicting switches from Taipei to Beijing ----
    spells = pd.read_csv(ROOT / "rajamandala" / "reference" / "taiwan_recognition.csv")
    switch_year = spells[spells["to_year"].between(2003, 2024)].groupby("iso3")["to_year"].max()
    no_dip = build_index(panel, spec=without({"recognizes_prc", "unga_vote_similarity"}), min_dims=4)
    roc = panel.loc[panel["recognizes_prc"] == 0, ["iso3", "year"]]
    roc = roc[roc["year"].between(2000, 2021)].merge(no_dip[["iso3", "year", "score"]], how="left").dropna()
    roc["switch_3y"] = [int(c in switch_year and y < switch_year[c] <= y + 3) for c, y in zip(roc["iso3"], roc["year"])]
    auc_tw, p_tw = perm_auc(roc["switch_3y"].to_numpy(), roc["score"].to_numpy())

    # ---- 2b. predicting SCO / BRICS accession, 2016-2025 ----
    mem = pd.read_csv(ROOT / "rajamandala" / "reference" / "memberships.csv")
    joiners = set(mem[mem["org"].isin(["SCO", "BRICS"]) & mem["joined"].between(2016, 2025)]["iso3"])
    members_2015 = set(mem[mem["org"].isin(["SCO", "BRICS"]) & (mem["joined"] <= 2015)]["iso3"])
    no_inst = build_index(panel, spec=without({"shared_memberships"}), min_dims=4)
    b15 = no_inst[(no_inst["year"] == 2015) & ~no_inst["iso3"].isin(members_2015)].dropna(subset=["score"])
    b15 = b15.assign(joined=b15["iso3"].isin(joiners).astype(int))
    auc_acc, p_acc = perm_auc(b15["joined"].to_numpy(), b15["score"].to_numpy())
    b15 = b15.assign(rank=b15["score"].rank(ascending=False))
    joiner_ranks = b15[b15["joined"] == 1].sort_values("rank")[["iso3", "rank"]]

    # ---- report ----
    lines = [
        "# Validation",
        "",
        "## 1. Agreement with an independent measure (Pardee FBIC)",
        "",
        "FBIC (Formal Bilateral Influence Capacity, Pardee Center, University of Denver; Harvard Dataverse "
        "doi:10.7910/DVN/SLLEIR, CC0) scores China's influence capacity over every country, combining "
        "bandwidth (the volume of economic, political and security interaction) with the target's "
        "dependence on China. `fbic_plus` is an extended version, available from 2010. Rank correlations "
        "across countries:",
        "",
        "| Year | Our index vs FBIC | vs FBIC-plus | Countries | Our China-minus-US vs FBIC China-minus-US | Countries |",
        "| --- | --- | --- | --- | --- | --- |",
        *[f"| {y} | {a:.2f} | {'–' if pd.isna(b) else f'{b:.2f}'} | {n} | {c:.2f} | {m} |" for y, a, b, n, c, m in level],
        "",
        f"Changes over time, rank correlation of each country's change: index 2010-2021 {chg_score:.2f} "
        f"({n_chg} countries); China-minus-US 2010-2024 {chg_rel:.2f} ({n_rel} countries).",
        "",
        f"Top 20 in 2021: {len(overlap)} countries in both ({', '.join(overlap)}). Only in ours: "
        f"{', '.join(only_ours)}. Only in FBIC's: {', '.join(only_fbic)}.",
        "",
        "Largest disagreements, 2021 (rank in ours vs rank in FBIC):",
        "",
        "- Ranked much higher by us: " + ", ".join(f"{r.iso3} ({r.r_ours:.0f} vs {r.r_fbic:.0f})" for r in higher_ours.itertuples()),
        "- Ranked much higher by FBIC: " + ", ".join(f"{r.iso3} ({r.r_ours:.0f} vs {r.r_fbic:.0f})" for r in higher_fbic.itertuples()),
        "",
        "Why they differ: FBIC counts the volume of interaction, so large economies with big absolute trade "
        "with China (Germany, the UK, Switzerland) and big commodity suppliers (Turkmenistan's gas, "
        "Venezuela's oil) rank higher there. Our index uses shares and percentile ranks and adds Chinese "
        "loans, infrastructure, telecoms, debt and soft power, which lifts smaller borrowers (Burkina Faso, "
        "Comoros, Malawi). Agreement on changes over time is weaker than on levels: the two indices mostly "
        "agree on who is close to China, less on who moved.",
        "",
        "## 2. Does a high score predict later moves toward China?",
        "",
        "**a. Switching recognition from Taipei to Beijing within 3 years.** Among country-years recognizing "
        f"Taipei (2000-2021; {len(roc)} country-years, {int(roc['switch_3y'].sum())} followed by a switch "
        "within 3 years), using the index rebuilt without recognition and UN votes: "
        f"AUC {auc_tw:.2f} (permutation p {fmt_p(p_tw)}). Each switch counts in up to three country-years, "
        "so this p-value is somewhat optimistic.",
        "",
        "**b. Joining SCO or BRICS in 2016-2025.** Among {n} countries outside both in 2015, using the 2015 "
        "index without memberships: AUC {auc:.2f} (permutation p {p}). The {k} joiners ranked: "
        .format(n=len(b15), auc=auc_acc, p=fmt_p(p_acc), k=len(joiner_ranks))
        + ", ".join(f"{r.iso3} {r.rank:.0f}" for r in joiner_ranks.itertuples()) + f" (of {len(b15)}).",
        "",
        "AUC 0.5 = no better than chance, 1 = perfect. Both tests have few positive cases, so the p-values "
        "carry most of the weight.",
        "",
        "## 3. Case studies",
        "",
        "See `12_case_studies.md`.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "11_validation.md").write_text("\n".join(lines) + "\n")
    (OUT / "11_validation.json").write_text(json.dumps({
        "fbic_level": {str(y): round(a, 3) for y, a, *_ in level},
        "fbic_relative": {str(y): round(c, 3) for y, _, _, _, c, _ in level},
        "fbic_change": round(chg_score, 3), "fbic_change_relative": round(chg_rel, 3),
        "top20_overlap": len(overlap),
        "taiwan_auc": round(auc_tw, 3), "taiwan_p": round(float(p_tw), 4),
        "accession_auc": round(auc_acc, 3), "accession_p": round(float(p_acc), 4),
    }, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
