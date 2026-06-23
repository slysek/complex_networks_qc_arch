"""Graph generators for the quantum processor topology study."""

from __future__ import annotations

from collections.abc import Callable

import networkx as nx

from src import project_config as config


def _with_integer_nodes(graph: nx.Graph) -> nx.Graph:
    mapping = {node: int(node) for node in graph.nodes}
    return nx.relabel_nodes(graph, mapping, copy=True)


def _annotate(
    graph: nx.Graph,
    topology: str,
    variant: str,
    seed: int | None = None,
) -> nx.Graph:
    graph.graph["topology"] = topology
    graph.graph["variant"] = variant
    if seed is not None:
        graph.graph["seed"] = int(seed)
    return graph


def _retry_connected(
    generator: Callable[[int], nx.Graph],
    seed: int,
    topology: str,
    max_attempts: int = 100,
) -> nx.Graph:
    for attempt in range(max_attempts):
        candidate_seed = seed + attempt * 10_000
        graph = generator(candidate_seed)
        if nx.is_connected(graph):
            return graph

    raise RuntimeError(
        f"Could not generate connected {topology} graph for seed={seed} "
        f"after {max_attempts} attempts."
    )


def generate_regular_ring() -> nx.Graph:
    graph = nx.Graph()
    graph.add_nodes_from(range(config.N_QUBITS))

    for node in range(config.N_QUBITS):
        graph.add_edge(node, (node + 1) % config.N_QUBITS)
        graph.add_edge(node, (node + 2) % config.N_QUBITS)

    return _annotate(graph, "regular_ring", "k4")


def generate_torus_2d(width: int = 6, height: int = 6) -> nx.Graph:
    if width * height != config.N_QUBITS:
        raise ValueError(
            f"Expected width * height == {config.N_QUBITS}, got {width * height}."
        )

    graph = nx.grid_2d_graph(width, height, periodic=True)
    mapping = {(x, y): x * height + y for x, y in graph.nodes}
    relabeled = nx.relabel_nodes(graph, mapping, copy=True)

    return _annotate(relabeled, "torus_2d", f"{width}x{height}")


def generate_erdos_renyi(seed: int, max_attempts: int = 100) -> nx.Graph:
    def generator(candidate_seed: int) -> nx.Graph:
        return nx.gnm_random_graph(config.N_QUBITS, config.N_EDGES, seed=candidate_seed)

    graph = _retry_connected(generator, seed, "erdos_renyi", max_attempts=max_attempts)
    graph = _with_integer_nodes(graph)
    return _annotate(graph, "erdos_renyi", "gnm", seed)


def generate_watts_strogatz(
    seed: int,
    rewiring_probability: float,
    max_attempts: int = 100,
) -> nx.Graph:
    def generator(candidate_seed: int) -> nx.Graph:
        return nx.watts_strogatz_graph(
            config.N_QUBITS,
            4,
            rewiring_probability,
            seed=candidate_seed,
        )

    graph = _retry_connected(
        generator,
        seed,
        "watts_strogatz",
        max_attempts=max_attempts,
    )
    graph = _with_integer_nodes(graph)
    return _annotate(graph, "watts_strogatz", f"p{rewiring_probability:g}", seed)


def generate_barabasi_albert(seed: int) -> nx.Graph:
    initial_graph = nx.complete_graph(5)
    graph = nx.barabasi_albert_graph(
        config.N_QUBITS,
        2,
        seed=seed,
        initial_graph=initial_graph,
    )
    graph = _with_integer_nodes(graph)
    return _annotate(graph, "barabasi_albert", "m2_k5", seed)
