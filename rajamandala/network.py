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
