"""Link prediction on the UN voting network (Phase 5): which countries become close partners?

A "tie" is an edge of the top-5 voting backbone (each country's five closest voting partners).
For a start year t, every pair not tied at t is a candidate; it "forms" if tied at t+5.
Signals, all measured at t: vote agreement; its change over the previous 3 years; common
neighbours and Adamic-Adar on the backbone; same region. A logistic regression learns how to
combine them on 2011 -> 2016 and is tested on 2019 -> 2024 against each single signal.

With about 190 countries and a handful of signals, a graph neural network would mostly overfit;
the plan's GNN is replaced by this transparent model, which sets the bar any later model must beat.

    python analysis/10_link_prediction.py
"""

import json
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from rajamandala.network import top_k_backbone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
K, GAP = 5, 5
TRAIN_START, TEST_START = 2011, 2019
SIGNALS = ["agree", "agree_chg3", "common_neighbours", "adamic_adar", "same_region"]


def load():
    e = pd.read_parquet(ROOT / "data" / "processed" / "edges.parquet")
    votes = e[e["layer"] == "diplomatic"]
    regions = (pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet", columns=["iso3", "region"])
               .drop_duplicates("iso3").set_index("iso3")["region"])
    by_year = {y: g for y, g in votes.groupby("year")}
    return by_year, regions


def candidates(by_year, regions, start: int, with_outcome: bool = True) -> pd.DataFrame:
    g0 = top_k_backbone(by_year[start], K)
    agree = {(a, b): w for a, b, w in zip(by_year[start]["source"], by_year[start]["target"], by_year[start]["weight"])}
    prev = by_year.get(start - 3)
    agree_prev = {(a, b): w for a, b, w in zip(prev["source"], prev["target"], prev["weight"])} if prev is not None else {}
    nodes = set(g0.nodes)
    later = None
    if with_outcome:
        g1 = top_k_backbone(by_year[start + GAP], K)
        nodes &= set(g1.nodes)
        later = {frozenset(x) for x in g1.edges()}
    rows = []
    pairs = [(a, b) for (a, b) in agree if a in nodes and b in nodes and not g0.has_edge(a, b)]
    aa = {(u, v): s for u, v, s in nx.adamic_adar_index(g0, pairs)}
    for a, b in pairs:
        rows.append({
            "a": a, "b": b, "agree": agree[(a, b)],
            "agree_chg3": agree[(a, b)] - agree_prev.get((a, b), np.nan),
            "common_neighbours": len(list(nx.common_neighbors(g0, a, b))),
            "adamic_adar": aa.get((a, b), 0.0),
            "same_region": float(regions.get(a) == regions.get(b)),
            "formed": float(frozenset((a, b)) in later) if with_outcome else np.nan,
        })
    d = pd.DataFrame(rows)
    d["agree_chg3"] = d["agree_chg3"].fillna(0)
    return d


def evaluate(y, score) -> tuple[float, float, float]:
    """AUC, average precision, and precision among the 100 highest-scored pairs."""
    top = np.argsort(-score)[:100]
    return roc_auc_score(y, score), average_precision_score(y, score), float(np.mean(y[top]))


def main() -> None:
    by_year, regions = load()
    train = candidates(by_year, regions, TRAIN_START)
    test = candidates(by_year, regions, TEST_START)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced"))
    model.fit(train[SIGNALS], train["formed"])

    y = test["formed"].to_numpy()
    results = [(s, *evaluate(y, test[s].to_numpy())) for s in ["agree", "adamic_adar", "common_neighbours", "agree_chg3"]]
    results.append(("model (all signals)", *evaluate(y, model.predict_proba(test[SIGNALS])[:, 1])))
    coefs = pd.Series(model[-1].coef_[0], index=SIGNALS).sort_values(ascending=False)

    # Forecast: ties likely to form after 2024 (refit on 2019 -> 2024 too)
    both = pd.concat([train, test])
    model.fit(both[SIGNALS], both["formed"])
    now = candidates(by_year, regions, 2024, with_outcome=False)
    now["p"] = model.predict_proba(now[SIGNALS])[:, 1]
    china = now[(now["a"] == "CHN") | (now["b"] == "CHN")].sort_values("p", ascending=False).head(8)
    us = now[(now["a"] == "USA") | (now["b"] == "USA")].sort_values("p", ascending=False).head(8)
    other = lambda r, x: r.b if r.a == x else r.a  # noqa: E731
    base_rate = test["formed"].mean()
    best = max(results, key=lambda r: r[1])

    lines = [
        "# Link prediction: new close voting partners",
        "",
        f"Tie = edge of the top-{K} voting backbone. Candidates: pairs not tied in the start year; outcome: "
        f"tied {GAP} years later. Trained on {TRAIN_START} -> {TRAIN_START + GAP} ({len(train):,} pairs), "
        f"tested on {TEST_START} -> {TEST_START + GAP} ({len(test):,} pairs, {int(y.sum())} formed, base "
        f"rate {base_rate:.2%}).",
        "",
        "| Score | AUC | Average precision | Precision in top 100 |",
        "| --- | --- | --- | --- |",
        *[f"| {n} | {a:.3f} | {ap:.3f} | {p:.0%} |" for n, a, ap, p in results],
        "",
        f"Best by AUC: {best[0]}. A random guess has AUC 0.5 and average precision {base_rate:.3f}.",
        "",
        "Model weights (standardized): " + ", ".join(f"`{k}` {v:+.2f}" for k, v in coefs.items()) + ".",
        "",
        "## Likely new close partners after 2024",
        "",
        "Probability that the pair joins the top-5 backbone within 5 years, from the model refit on both periods.",
        "",
        "| China with | Probability | | US with | Probability |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {other(c, 'CHN')} | {c.p:.0%} | | {other(u, 'USA')} | {u.p:.0%} |" for c, u in zip(china.itertuples(), us.itertuples())],
        "",
        "Probabilities come from a balanced-class model, so read them as a ranking, not as calibrated odds.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "10_link_prediction.md").write_text("\n".join(lines) + "\n")
    (OUT / "10_link_prediction.json").write_text(json.dumps({
        "scores": {n: {"auc": round(a, 3), "ap": round(ap, 3), "p100": round(p, 3)} for n, a, ap, p in results},
        "china_next": [[other(c, "CHN"), round(c.p, 3)] for c in china.itertuples()],
        "us_next": [[other(u, "USA"), round(u.p, 3)] for u in us.itertuples()],
    }))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
