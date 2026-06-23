from src.circuits import (
    flatten_interaction_rows,
    generate_hub_spoke_circuit,
    generate_local_2d_circuit,
    generate_modular_circuit,
    generate_random_circuit,
)


def test_random_circuit_is_reproducible_and_has_expected_layers():
    first = generate_random_circuit(layers=3, seed=1, pairs_per_layer=4)
    second = generate_random_circuit(layers=3, seed=1, pairs_per_layer=4)

    assert first == second
    assert first.circuit_id == "random_layers3_seed1"
    assert len(first.layers) == 3
    assert all(len(layer) == 4 for layer in first.layers)
    assert all(u != v for layer in first.layers for u, v in layer)


def test_local_2d_circuit_uses_grid_neighbors():
    circuit = generate_local_2d_circuit(layers=4, seed=0)
    allowed_distances = {1, 5, 6, 30}

    assert circuit.circuit_id == "local_2d_layers4_seed0"
    assert len(circuit.layers) == 4
    for layer in circuit.layers:
        for u, v in layer:
            assert abs(u - v) in allowed_distances


def test_hub_spoke_circuit_uses_center_qubit():
    circuit = generate_hub_spoke_circuit(layers=5, seed=0, center=3)

    assert circuit.circuit_type == "hub_spoke"
    assert len(circuit.layers) == 5
    assert all(pair[0] == 3 for layer in circuit.layers for pair in layer)


def test_modular_circuit_prefers_within_module_pairs():
    circuit = generate_modular_circuit(layers=4, seed=2, pairs_per_layer=8)
    rows = flatten_interaction_rows(circuit)

    assert rows[0]["circuit_id"] == "modular_layers4_seed2"
    assert len(rows) == 32
    within = sum(row["same_module"] for row in rows)
    assert within > len(rows) // 2
