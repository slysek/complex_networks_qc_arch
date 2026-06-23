"""Persistence helpers for generated topology graphs."""

from __future__ import annotations

from pathlib import Path

import networkx as nx


def graph_filename(graph: nx.Graph, artifact: str = "graph", ext: str = "graphml") -> str:
    topology = graph.graph.get("topology", "unknown")
    variant = graph.graph.get("variant", "default")
    seed = graph.graph.get("seed")

    if seed is None:
        return f"{topology}_{variant}_{artifact}.{ext}"
    return f"{topology}_{variant}_seed{seed}_{artifact}.{ext}"


def save_graphml(graph: nx.Graph, output_dir: str | Path) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    path = output_path / graph_filename(graph)
    nx.write_graphml(graph, path)
    return path


def load_graphml(path: str | Path) -> nx.Graph:
    loaded = nx.read_graphml(path, node_type=int)
    return nx.Graph(loaded)
