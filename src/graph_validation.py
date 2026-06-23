"""Validation helpers for generated topology graphs."""

from __future__ import annotations

from dataclasses import dataclass

import networkx as nx

from src import project_config as config


@dataclass(frozen=True)
class GraphValidationResult:
    topology: str
    variant: str
    seed: int | None
    node_count: int
    edge_count: int
    mean_degree: float
    is_connected: bool
    is_directed: bool
    self_loop_count: int
    isolate_count: int
    errors: tuple[str, ...]

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_graph(graph: nx.Graph) -> GraphValidationResult:
    node_count = graph.number_of_nodes()
    edge_count = graph.number_of_edges()
    degrees = dict(graph.degree())
    mean_degree = sum(degrees.values()) / node_count if node_count else 0.0
    is_connected = nx.is_connected(graph) if node_count else False
    self_loop_count = nx.number_of_selfloops(graph)
    isolate_count = len(list(nx.isolates(graph)))

    errors: list[str] = []
    if node_count != config.N_QUBITS:
        errors.append(f"expected {config.N_QUBITS} nodes, got {node_count}")
    if edge_count != config.N_EDGES:
        errors.append(f"expected {config.N_EDGES} edges, got {edge_count}")
    if graph.is_directed():
        errors.append("expected undirected graph")
    if self_loop_count:
        errors.append(f"expected no self-loops, got {self_loop_count}")
    if isolate_count:
        errors.append(f"expected no isolated nodes, got {isolate_count}")
    if not is_connected:
        errors.append("expected connected graph")
    if mean_degree != config.MEAN_DEGREE:
        errors.append(f"expected mean degree {config.MEAN_DEGREE}, got {mean_degree}")

    return GraphValidationResult(
        topology=str(graph.graph.get("topology", "unknown")),
        variant=str(graph.graph.get("variant", "unknown")),
        seed=graph.graph.get("seed"),
        node_count=node_count,
        edge_count=edge_count,
        mean_degree=mean_degree,
        is_connected=is_connected,
        is_directed=graph.is_directed(),
        self_loop_count=self_loop_count,
        isolate_count=isolate_count,
        errors=tuple(errors),
    )
