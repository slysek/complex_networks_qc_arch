import networkx as nx

from src.circuits import InteractionCircuit
from src.qiskit_mapping import (
    estimate_qiskit_mapping_cost,
    interaction_circuit_to_qiskit,
    write_transpiled_qiskit_circuit,
)


def test_interaction_circuit_to_qiskit_preserves_two_qubit_ops():
    circuit = InteractionCircuit(
        circuit_id="tiny",
        circuit_type="test",
        depth_layers=2,
        seed=0,
        layers=(((0, 1),), ((1, 2),)),
    )

    quantum_circuit = interaction_circuit_to_qiskit(circuit, qubit_count=3)

    assert quantum_circuit.num_qubits == 3
    assert quantum_circuit.count_ops()["cx"] == 2


def test_estimate_qiskit_mapping_cost_reports_swap_overhead_on_line():
    graph = nx.path_graph(3)
    graph.graph.update({"topology": "line", "variant": "n3"})
    circuit = InteractionCircuit(
        circuit_id="far",
        circuit_type="test",
        depth_layers=1,
        seed=0,
        layers=(((0, 2),),),
    )

    row = estimate_qiskit_mapping_cost(graph, circuit, seed_transpiler=42)

    assert row["graph_id"] == "line_n3"
    assert row["circuit_id"] == "far"
    assert row["qiskit_swap_count"] >= 1
    assert row["qiskit_depth"] >= circuit.depth_layers
    assert row["qiskit_2q_gates"] >= circuit.two_qubit_gate_count


def test_write_transpiled_qiskit_circuit_creates_qpy_file(tmp_path):
    graph = nx.path_graph(3)
    graph.graph.update({"topology": "line", "variant": "n3"})
    circuit = InteractionCircuit(
        circuit_id="far",
        circuit_type="test",
        depth_layers=1,
        seed=0,
        layers=(((0, 2),),),
    )

    path = write_transpiled_qiskit_circuit(graph, circuit, tmp_path)

    assert path.name == "line_n3_far_transpiled.qpy"
    assert path.exists()
    assert path.stat().st_size > 0