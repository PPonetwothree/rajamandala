"""Multilayer network: one layer per dimension, edges from China (or between countries).

Edge table columns: ``source``, ``target``, ``layer``, ``year``, ``weight``.
"""

from __future__ import annotations

import networkx as nx
import pandas as pd


def build_layers(edges: pd.DataFrame, year: int) -> dict[str, nx.DiGraph]:
    """One directed weighted graph per layer for a given year."""
    layers: dict[str, nx.DiGraph] = {}
    for layer, df in edges[edges["year"] == year].groupby("layer"):
        g = nx.DiGraph(layer=layer)
        for row in df.itertuples(index=False):
            w = g.get_edge_data(row.source, row.target, {"weight": 0})["weight"]
            g.add_edge(row.source, row.target, weight=w + float(row.weight))
        layers[layer] = g
    return layers


def flatten(layers: dict[str, nx.DiGraph], layer_weights: dict[str, float] | None = None) -> nx.DiGraph:
    """Collapse layers into one graph; each layer's weights are scaled to max 1 first."""
    g = nx.DiGraph()
    for name, layer in layers.items():
        lw = 1.0 if layer_weights is None else layer_weights.get(name, 0.0)
        wmax = max((d["weight"] for *_, d in layer.edges(data=True)), default=1.0) or 1.0
        for u, v, d in layer.edges(data=True):
            prev = g.get_edge_data(u, v, {"weight": 0})["weight"]
            g.add_edge(u, v, weight=prev + lw * d["weight"] / wmax)
    return g


def centralities(g: nx.DiGraph) -> pd.DataFrame:
    """Weighted degree, PageRank and betweenness for every node."""
    und = g.to_undirected()
    # betweenness treats weight as distance, so use inverse strength
    for _, _, d in und.edges(data=True):
        d["distance"] = 1.0 / d["weight"] if d["weight"] > 0 else float("inf")
    return pd.DataFrame(
        {
            "strength": dict(g.degree(weight="weight")),
            "pagerank": nx.pagerank(g, weight="weight"),
            "betweenness": nx.betweenness_centrality(und, weight="distance"),
        }
    ).rename_axis("node").reset_index()


def communities(g: nx.DiGraph, seed: int = 0) -> dict[str, int]:
    """Louvain blocs on the undirected graph (Leiden via leidenalg in Phase 4)."""
    parts = nx.community.louvain_communities(g.to_undirected(), weight="weight", seed=seed)
    return {node: i for i, part in enumerate(parts) for node in part}


def layer_overlap(a: nx.DiGraph, b: nx.DiGraph) -> float:
    """Jaccard overlap of edge sets: do loan ties coincide with voting ties?"""
    ea, eb = set(a.edges()), set(b.edges())
    return len(ea & eb) / len(ea | eb) if ea | eb else 0.0


def top_k_backbone(pairs: pd.DataFrame, k: int = 5) -> nx.Graph:
    """Undirected graph keeping, for every node, its k strongest ties (union over nodes).

    ``pairs`` has columns source, target, weight with each undirected pair once (as the
    diplomatic layer stores UN vote agreement). A complete similarity graph has no structure to
    see; keeping each country's closest partners exposes the blocs.
    """
    both = pd.concat([pairs, pairs.rename(columns={"source": "target", "target": "source"})])
    top = both.sort_values("weight", ascending=False).groupby("source").head(k)
    g = nx.Graph()
    for a, b, w in zip(top["source"], top["target"], top["weight"]):
        if not g.has_edge(a, b):
            g.add_edge(a, b, weight=float(w), distance=max(1e-6, 1.0 - float(w)))
    return g


def adjusted_rand(a: dict, b: dict) -> float:
    """Adjusted Rand index between two partitions given as {node: label}, on shared nodes."""
    from math import comb

    nodes = sorted(set(a) & set(b))
    if len(nodes) < 2:
        return float("nan")
    table = pd.crosstab(pd.Series([a[n] for n in nodes]), pd.Series([b[n] for n in nodes]))
    sum_cells = sum(comb(int(v), 2) for v in table.to_numpy().ravel())
    sum_rows = sum(comb(int(v), 2) for v in table.sum(axis=1))
    sum_cols = sum(comb(int(v), 2) for v in table.sum(axis=0))
    expected = sum_rows * sum_cols / comb(len(nodes), 2)
    maximum = (sum_rows + sum_cols) / 2
    return (sum_cells - expected) / (maximum - expected) if maximum != expected else 1.0
