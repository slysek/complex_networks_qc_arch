"""Robustness curves under random failures and targeted attacks."""

from __future__ import annotations

import random

import networkx as nx

from src.identifiers import graph_id


def largest_component_fraction(graph: nx.Graph, removed_nodes: list[int]) -> float:
    remaining = graph.copy()
    remaining.remove_nodes_from(removed_nodes)
    if remaining.number_of_nodes() == 0:
        return 0.0
    largest = max(nx.connected_components(remaining), key=len)
    return len(largest) / graph.number_of_nodes()


def _removal_order(graph: nx.Graph, strategy: str, seed: int) -> list[int]:
    nodes = list(graph.nodes)
    if strategy == "random_failure":
        rng = random.Random(seed)
        rng.shuffle(nodes)
        return nodes
    if strategy == "degree_attack":
        return sorted(nodes, key=lambda node: (-graph.degree[node], node))
    if strategy == "betweenness_attack":
        betweenness = nx.betweenness_centrality(graph)
        return sorted(nodes, key=lambda node: (-betweenness[node], node))
    raise ValueError(f"Unknown robustness strategy: {strategy}")


def robustness_rows(
    graph: nx.Graph,
    fractions=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5),
    seed: int = 0,
) -> list[dict[str, object]]:
    base = {
        "graph_id": graph_id(graph),
        "topology": graph.graph.get("topology", "unknown"),
        "variant": graph.graph.get("variant", "unknown"),
        "graph_seed": graph.graph.get("seed"),
    }
    rows = []
    for strategy in ("random_failure", "degree_attack", "betweenness_attack"):
        order = _removal_order(graph, strategy, seed)
        for fraction in fractions:
            removed_count = int(round(fraction * graph.number_of_nodes()))
            removed = order[:removed_count]
            rows.append(
                {
                    **base,
                    "strategy": strategy,
                    "removed_fraction": float(fraction),
                    "removed_count": removed_count,
                    "largest_component_fraction": largest_component_fraction(graph, removed),
                }
            )
    return rows
