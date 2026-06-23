"""Small Qiskit transpilation sample for validating routing estimates."""

from __future__ import annotations

from pathlib import Path

import networkx as nx
from qiskit import QuantumCircuit, qpy, transpile
from qiskit.transpiler import CouplingMap

from src import project_config as config
from src.circuits import (
    InteractionCircuit,
    generate_hub_spoke_circuit,
    generate_local_2d_circuit,
    generate_modular_circuit,
    generate_random_circuit,
)
from src.identifiers import graph_id
from src.topologies import (
    generate_barabasi_albert,
    generate_erdos_renyi,
    generate_regular_ring,
    generate_torus_2d,
    generate_watts_strogatz,
)


def interaction_circuit_to_qiskit(
    circuit: InteractionCircuit,
    qubit_count: int = config.N_QUBITS,
) -> QuantumCircuit:
    quantum_circuit = QuantumCircuit(qubit_count)
    for layer in circuit.layers:
        for control, target in layer:
            quantum_circuit.cx(control, target)
    return quantum_circuit


def coupling_map_from_graph(graph: nx.Graph) -> CouplingMap:
    directed_edges = []
    for u, v in graph.edges:
        directed_edges.append((int(u), int(v)))
        directed_edges.append((int(v), int(u)))
    return CouplingMap(directed_edges)


def transpile_interaction_circuit(
    graph: nx.Graph,
    circuit: InteractionCircuit,
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
) -> QuantumCircuit:
    original = interaction_circuit_to_qiskit(circuit, qubit_count=graph.number_of_nodes())
    return transpile(
        original,
        coupling_map=coupling_map_from_graph(graph),
        basis_gates=["cx", "swap", "h", "x", "rz", "sx"],
        optimization_level=optimization_level,
        seed_transpiler=seed_transpiler,
    )


def _two_qubit_gate_count(operations: dict[str, int]) -> int:
    return int(sum(operations.get(name, 0) for name in ("cx", "cz", "ecr", "swap")))


def estimate_qiskit_mapping_cost(
    graph: nx.Graph,
    circuit: InteractionCircuit,
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
) -> dict[str, object]:
    compiled = transpile_interaction_circuit(
        graph,
        circuit,
        seed_transpiler=seed_transpiler,
        optimization_level=optimization_level,
    )
    operations = dict(compiled.count_ops())
    qiskit_depth = int(compiled.depth())
    qiskit_2q_gates = _two_qubit_gate_count(operations)

    return {
        "graph_id": graph_id(graph),
        "topology": graph.graph.get("topology", "unknown"),
        "variant": graph.graph.get("variant", "unknown"),
        "graph_seed": graph.graph.get("seed"),
        "circuit_id": circuit.circuit_id,
        "circuit_type": circuit.circuit_type,
        "circuit_seed": circuit.seed,
        "layers": circuit.depth_layers,
        "qiskit_depth": qiskit_depth,
        "qiskit_2q_gates": qiskit_2q_gates,
        "qiskit_swap_count": int(operations.get("swap", 0)),
        "qiskit_r_depth": qiskit_depth / circuit.depth_layers if circuit.depth_layers else None,
        "qiskit_r_2q": (
            qiskit_2q_gates / circuit.two_qubit_gate_count
            if circuit.two_qubit_gate_count
            else None
        ),
        "seed_transpiler": seed_transpiler,
        "optimization_level": optimization_level,
    }


def transpiled_circuit_filename(graph: nx.Graph, circuit: InteractionCircuit) -> str:
    return f"{graph_id(graph)}_{circuit.circuit_id}_transpiled.qpy"


def write_transpiled_qiskit_circuit(
    graph: nx.Graph,
    circuit: InteractionCircuit,
    output_dir: str | Path,
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    compiled = transpile_interaction_circuit(
        graph,
        circuit,
        seed_transpiler=seed_transpiler,
        optimization_level=optimization_level,
    )
    path = output_path / transpiled_circuit_filename(graph, circuit)
    with path.open("wb") as handle:
        qpy.dump(compiled, handle)
    return path


def representative_qiskit_graphs() -> list[nx.Graph]:
    return [
        generate_regular_ring(),
        generate_torus_2d(),
        generate_erdos_renyi(seed=0),
        generate_watts_strogatz(seed=0, rewiring_probability=0.1),
        generate_barabasi_albert(seed=0),
    ]


def representative_qiskit_circuits(
    layers: int = 2,
    seed: int = 0,
) -> list[InteractionCircuit]:
    return [
        generate_random_circuit(layers=layers, seed=seed, pairs_per_layer=6),
        generate_local_2d_circuit(layers=layers, seed=seed),
        generate_hub_spoke_circuit(layers=layers, seed=seed),
        generate_modular_circuit(layers=layers, seed=seed, pairs_per_layer=6),
    ]


def representative_qiskit_rows(
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
) -> list[dict[str, object]]:
    rows = []
    for graph in representative_qiskit_graphs():
        for circuit in representative_qiskit_circuits():
            rows.append(
                estimate_qiskit_mapping_cost(
                    graph,
                    circuit,
                    seed_transpiler=seed_transpiler,
                    optimization_level=optimization_level,
                )
            )
    return rows


def write_representative_qiskit_circuits(output_dir: str | Path) -> list[Path]:
    paths = []
    for graph in representative_qiskit_graphs():
        for circuit in representative_qiskit_circuits():
            paths.append(write_transpiled_qiskit_circuit(graph, circuit, output_dir))
    return paths