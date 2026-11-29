"""Network analysis (Phase 4): voting blocs, polarization, brokers, layer overlap, inner circle.

UN voting is the one layer linking every pair of countries, so blocs and brokers come from it:
each year, keep every country's 5 closest voting partners (a top-k backbone) and find
communities with Louvain (fixed seed). China-centred layers (trade, loans, arms...) are stars,
so for them the question is overlap: are the countries tied to China in one way also tied in others?

    python analysis/06_network.py

Outputs: analysis/results/06_network.md and .json, analysis/results/voting_blocs.csv
"""

import json
from pathlib import Path

import networkx as nx
import pandas as pd

from rajamandala.dimensions import DIMENSIONS
from rajamandala.network import adjusted_rand, top_k_backbone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
K = 5
SEED = 1
SEEDS = range(20)  # consensus: Louvain is randomized, so membership = share of 20 runs
SNAPSHOTS = [2000, 2008, 2016, 2024]


def blocs(g: nx.Graph, seed: int = SEED) -> dict:
    parts = nx.community.louvain_communities(g, weight="weight", seed=seed)
    parts = sorted(parts, key=len, reverse=True)
    return {n: i for i, p in enumerate(parts) for n in p}, parts


def co_membership(g: nx.Graph, anchor: str) -> dict:
    """Share of Louvain runs (different seeds) in which each node lands in the anchor's bloc."""
    counts = dict.fromkeys(g.nodes, 0)
    for seed in SEEDS:
        lab, _ = blocs(g, seed)
        for n in g.nodes:
            counts[n] += lab[n] == lab.get(anchor)
    return {n: c / len(SEEDS) for n, c in counts.items()}


def main() -> None:
    edges = pd.read_parquet(ROOT / "data" / "processed" / "edges.parquet")
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    votes = edges[edges["layer"] == "diplomatic"]

    agree = {}  # (year) -> {(a, b): agreement}
    rows, label, graphs = [], {}, {}
    for year, g in votes.groupby("year"):
        agree[year] = {(a, b): w for a, b, w in zip(g["source"], g["target"], g["weight"])}
        G = top_k_backbone(g, K)
        graphs[year] = G
        lab, parts = blocs(G)
        label[year] = lab
        cb = lab.get("CHN")
        ub = lab.get("USA")
        rows.append({
            "year": year, "countries": G.number_of_nodes(), "blocs": len(parts),
            "modularity": nx.community.modularity(G, parts, weight="weight"),
            "china_bloc_size": len(parts[cb]) if cb is not None else 0,
            "us_bloc_size": len(parts[ub]) if ub is not None else 0,
            "same_bloc": cb == ub,
        })
    by_year = pd.DataFrame(rows).set_index("year")
    years = sorted(label)
    by_year["stability"] = [float("nan")] + [adjusted_rand(label[y - 1], label[y]) for y in years[1:]]

    def pair(year, a, b):
        return agree[year].get(tuple(sorted((a, b))))

    consensus_cn = {y: co_membership(graphs[y], "CHN") for y in years}
    consensus_us = {y: co_membership(graphs[y], "USA") for y in years}
    by_year["china_bloc_size"] = [sum(v >= 0.5 for v in consensus_cn[y].values()) for y in by_year.index]
    by_year["us_bloc_size"] = [sum(v >= 0.5 for v in consensus_us[y].values()) for y in by_year.index]

    # Polarization: how much do China's bloc and the US's bloc agree with each other?
    polar = []
    for y in years:
        lab = label[y]
        cn = [n for n in lab if consensus_cn[y].get(n, 0) >= 0.5]
        us = [n for n in lab if consensus_us[y].get(n, 0) >= 0.5]
        between = [pair(y, a, b) for a in cn for b in us if a != b]
        within_cn = [pair(y, a, b) for i, a in enumerate(cn) for b in cn[i + 1:]]
        within_us = [pair(y, a, b) for i, a in enumerate(us) for b in us[i + 1:]]
        mean = lambda xs: pd.Series([x for x in xs if x is not None]).mean()  # noqa: E731
        polar.append({"year": y, "within_china_bloc": mean(within_cn), "within_us_bloc": mean(within_us),
                      "between_blocs": mean(between), "china_us_direct": pair(y, "CHN", "USA")})
    polar = pd.DataFrame(polar).set_index("year")

    # Consensus membership: share of 20 Louvain runs in China's / the US's bloc, every year
    members = []
    for y in years:
        cn, us = consensus_cn[y], consensus_us[y]
        for n in graphs[y].nodes:
            members.append({"year": y, "iso3": n, "bloc": label[y][n], "with_china": cn[n], "with_us": us[n]})
    members = pd.DataFrame(members)
    members.round(2).to_csv(OUT / "voting_blocs.csv", index=False)

    allies = (members[members["iso3"].isin(["DEU", "FRA", "GBR", "ITA", "JPN"])]
              .groupby("year")["with_us"].mean().to_dict())

    def bloc_of(col, y):
        m = members[(members["year"] == y) & (members[col] >= 0.5)]
        return sorted(m["iso3"])

    china_bloc = {y: bloc_of("with_china", y) for y in SNAPSHOTS}
    us_bloc = {y: bloc_of("with_us", y) for y in SNAPSHOTS}
    share_cn = members.pivot_table(index="iso3", columns="year", values="with_china").fillna(0)
    early = share_cn[[y for y in years if y <= 2008]].mean(axis=1)
    late = share_cn[[y for y in years if y >= 2017]].mean(axis=1)
    joined = sorted(late[(late >= 0.5) & (early <= 0.2)].index)
    left = sorted(early[(early >= 0.5) & (late <= 0.2)].index)
    core = sorted(share_cn.index[(share_cn.mean(axis=1) >= 0.6) & (share_cn.index != "CHN")])

    # Brokers: betweenness on the 2024 backbone (distance = 1 - agreement)
    G24 = graphs[2024]
    btw = pd.Series(nx.betweenness_centrality(G24, weight="distance")).sort_values(ascending=False)
    def which(n):
        if consensus_cn[2024].get(n, 0) >= 0.5:
            return "China's bloc"
        return "US bloc" if consensus_us[2024].get(n, 0) >= 0.5 else "other bloc"

    brokers = [(n, v, which(n)) for n, v in btw.head(10).items()]
    cores = nx.core_number(G24)

    # Layer overlap: rank correlations between China dimension scores across countries
    d21 = idx[idx["year"] == 2021].set_index("iso3")[list(DIMENSIONS)].dropna(how="all")
    corr = d21.corr(method="spearman").round(2)
    strongest = (corr.where(~pd.DataFrame(
        [[i >= j for j in range(len(corr))] for i in range(len(corr))], index=corr.index, columns=corr.columns))
        .stack().dropna().sort_values(ascending=False))

    # Inner circle: high on most dimensions at once
    high = (d21 >= 0.75).sum(axis=1)
    have = d21.notna().sum(axis=1)
    inner = sorted(high[(high >= 5) & (have >= 6)].index)

    # ---------- report ----------
    fmt = lambda xs: ", ".join(xs)  # noqa: E731
    snap = by_year.loc[SNAPSHOTS]
    lines = [
        "# Network analysis",
        "",
        f"Voting blocs: each year, every country keeps its {K} closest UN voting partners; Louvain "
        f"communities on that backbone. Louvain is randomized, so it is run {len(SEEDS)} times per year "
        "and a country counts as in China's (or the US's) bloc when it lands there in at least half "
        "the runs. Bloc counts and modularity come from a single run (seed 1); bloc sizes use the consensus.",
        "",
        "## Blocs over time",
        "",
        "| Year | Countries | Blocs | Modularity | China's bloc | US bloc |",
        "| --- | --- | --- | --- | --- | --- |",
        *[f"| {y} | {r.countries} | {r.blocs} | {r.modularity:.2f} | {r.china_bloc_size} | {r.us_bloc_size} |"
          for y, r in snap.iterrows()],
        "",
        f"Year-to-year bloc stability (adjusted Rand index): median {by_year['stability'].median():.2f}, "
        f"lowest {by_year['stability'].min():.2f} in {int(by_year['stability'].idxmin())}.",
        "",
        "## China's voting bloc",
        "",
        *[f"- **{y}** ({len(china_bloc[y])}): {fmt(china_bloc[y])}" for y in SNAPSHOTS],
        "",
        f"Most consistently with China (average share of runs over all years ≥ 0.6): {fmt(core) or 'none'}.",
        "",
        f"Joined China's bloc (average share ≥ 0.5 in 2017-2024, ≤ 0.2 in 2000-2008): {fmt(joined) or 'none'}.",
        "",
        f"Left China's bloc (the reverse): {fmt(left) or 'none'}.",
        "",
        "## The US voting bloc",
        "",
        *[f"- **{y}** ({len(us_bloc[y])}): {fmt(us_bloc[y])}" for y in SNAPSHOTS],
        "",
        "How often Germany, France, the UK, Italy and Japan land in the US bloc (share of runs): "
        + ", ".join(f"{y} {allies.get(y, float('nan')):.0%}" for y in range(2000, 2025, 4)) + ". "
        "Through the 2010s Europe and Japan often formed a bloc of their own; since 2020 they vote "
        "with the US in every run.",
        "",
        "## Polarization",
        "",
        "Average UN vote agreement within each bloc and between them.",
        "",
        "| Year | Within China's bloc | Within US bloc | Between the two blocs | China-US directly |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {y} | {r.within_china_bloc:.2f} | {r.within_us_bloc:.2f} | {r.between_blocs:.2f} | {r.china_us_direct:.2f} |"
          for y, r in polar.loc[SNAPSHOTS].iterrows()],
        "",
        "## Brokers, 2024",
        "",
        "Highest betweenness on the voting backbone: countries on the shortest paths between others, "
        "linking blocs.",
        "",
        "| Country | Betweenness | Bloc |",
        "| --- | --- | --- |",
        *[f"| {n} | {v:.3f} | {b} |" for n, v, b in brokers],
        "",
        f"k-core: China sits in the {cores.get('CHN')}-core of the 2024 backbone (deepest core: "
        f"{max(cores.values())}); the US in the {cores.get('USA')}-core.",
        "",
        "## Do the layers overlap?",
        "",
        "Rank correlation across countries between China dimension scores, 2021. High values mean "
        "the same countries are tied to China in both ways.",
        "",
        corr.to_markdown(),
        "",
        "Strongest pairs: " + "; ".join(f"{a}-{b} {v:.2f}" for (a, b), v in strongest.head(3).items())
        + ". Weakest: " + "; ".join(f"{a}-{b} {v:.2f}" for (a, b), v in strongest.tail(3).items()) + ".",
        "",
        "## China's inner circle, 2021",
        "",
        f"Countries in the top quarter (score ≥ 0.75) on at least 5 of 8 dimensions: {fmt(inner)} "
        f"({len(inner)} countries).",
        "",
    ]
    (OUT / "06_network.md").write_text("\n".join(lines) + "\n")
    summary = {
        "china_bloc": {str(y): china_bloc[y] for y in SNAPSHOTS},
        "us_bloc_size": {str(y): len(us_bloc[y]) for y in SNAPSHOTS},
        "most_consistent": core, "joined": joined, "left": left,
        "allies_with_us": {str(y): round(v, 2) for y, v in allies.items()},
        "between_blocs": {str(y): round(v, 3) for y, v in polar["between_blocs"].items()},
        "brokers_2024": [[n, round(v, 3), b] for n, v, b in brokers],
        "inner_circle_2021": inner,
    }
    (OUT / "06_network.json").write_text(json.dumps(summary, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
