"""Stable identifiers for project artifacts."""

from __future__ import annotations

import networkx as nx


def graph_id(graph: nx.Graph) -> str:
    topology = str(graph.graph.get("topology", "unknown"))
    variant = str(graph.graph.get("variant", "default"))
    seed = graph.graph.get("seed")
    if seed is None:
        return f"{topology}_{variant}"
    return f"{topology}_{variant}_seed{seed}"
