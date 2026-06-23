import networkx as nx

from src.circuits import InteractionCircuit
from src.mapping_costs import estimate_mapping_cost


def test_adjacent_interactions_have_zero_swap_overhead():
    graph = nx.path_graph(4)
    graph.graph.update({"topology": "path", "variant": "n4"})
    circuit = InteractionCircuit(
        circuit_id="adjacent",
        circuit_type="test",
        depth_layers=1,
        seed=0,
        layers=(((1, 2),),),
    )

    row = estimate_mapping_cost(graph, circuit)

    assert row["swap_count"] == 0
    assert row["c_dist"] == 0
    assert row["compiled_2q_gates"] == 1
    assert row["r_2q"] == 1.0


def test_distance_three_interaction_costs_two_swaps():
    graph = nx.path_graph(4)
    graph.graph.update({"topology": "path", "variant": "n4"})
    circuit = InteractionCircuit(
        circuit_id="far",
        circuit_type="test",
        depth_layers=1,
        seed=0,
        layers=(((0, 3),),),
    )

    row = estimate_mapping_cost(graph, circuit)

    assert row["swap_count"] == 2
    assert row["c_dist"] == 2
    assert row["compiled_2q_gates"] == 7
    assert row["compiled_depth"] == 3
    assert row["r_depth"] == 3.0
