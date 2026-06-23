"""Shortest-path routing cost estimates for interaction circuits."""

from __future__ import annotations

import networkx as nx

from src.circuits import InteractionCircuit
from src.identifiers import graph_id


def estimate_mapping_cost(
    graph: nx.Graph,
    circuit: InteractionCircuit,
    shortest_paths: dict[int, dict[int, int]] | None = None,
) -> dict[str, object]:
    lengths = shortest_paths if shortest_paths is not None else dict(nx.all_pairs_shortest_path_length(graph))
    swap_count = 0
    c_dist = 0
    compiled_depth = 0

    for layer in circuit.layers:
        layer_overhead = 0
        for u, v in layer:
            distance = lengths[u][v]
            overhead = max(distance - 1, 0)
            swap_count += overhead
            c_dist += overhead
            layer_overhead = max(layer_overhead, overhead)
        compiled_depth += 1 + layer_overhead

    original_2q_gates = circuit.two_qubit_gate_count
    compiled_2q_gates = original_2q_gates + 3 * swap_count
    original_depth = circuit.depth_layers

    return {
        "graph_id": graph_id(graph),
        "topology": graph.graph.get("topology", "unknown"),
        "variant": graph.graph.get("variant", "unknown"),
        "graph_seed": graph.graph.get("seed"),
        "circuit_id": circuit.circuit_id,
        "circuit_type": circuit.circuit_type,
        "circuit_seed": circuit.seed,
        "layers": circuit.depth_layers,
        "original_depth": original_depth,
        "compiled_depth": compiled_depth,
        "original_2q_gates": original_2q_gates,
        "compiled_2q_gates": compiled_2q_gates,
        "swap_count": int(swap_count),
        "c_dist": int(c_dist),
        "r_depth": compiled_depth / original_depth if original_depth else None,
        "r_2q": compiled_2q_gates / original_2q_gates if original_2q_gates else None,
        "mapping_method": "shortest_path_swap_estimator",
    }
