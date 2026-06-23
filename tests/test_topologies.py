import networkx as nx

from src import project_config as config
from src.topologies import (
    generate_barabasi_albert,
    generate_erdos_renyi,
    generate_regular_ring,
    generate_torus_2d,
    generate_watts_strogatz,
)


def assert_basic_contract(graph):
    assert isinstance(graph, nx.Graph)
    assert graph.number_of_nodes() == config.N_QUBITS
    assert graph.number_of_edges() == config.N_EDGES
    assert nx.is_connected(graph)
    assert nx.number_of_selfloops(graph) == 0
    assert not list(nx.isolates(graph))


def test_regular_ring_has_expected_contract_and_degree():
    graph = generate_regular_ring()

    assert_basic_contract(graph)
    assert set(dict(graph.degree()).values()) == {4}
    assert graph.graph["topology"] == "regular_ring"
    assert graph.graph["variant"] == "k4"


def test_torus_has_expected_contract_and_degree():
    graph = generate_torus_2d()

    assert_basic_contract(graph)
    assert set(dict(graph.degree()).values()) == {4}
    assert graph.graph["topology"] == "torus_2d"
    assert graph.graph["variant"] == "6x6"


def test_erdos_renyi_examples_are_connected_and_reproducible():
    first = generate_erdos_renyi(seed=0)
    second = generate_erdos_renyi(seed=0)

    assert_basic_contract(first)
    assert set(first.edges()) == set(second.edges())
    assert first.graph["topology"] == "erdos_renyi"
    assert first.graph["seed"] == 0


def test_watts_strogatz_examples_are_connected_and_reproducible():
    first = generate_watts_strogatz(seed=0, rewiring_probability=0.1)
    second = generate_watts_strogatz(seed=0, rewiring_probability=0.1)

    assert_basic_contract(first)
    assert set(first.edges()) == set(second.edges())
    assert first.graph["topology"] == "watts_strogatz"
    assert first.graph["variant"] == "p0.1"
    assert first.graph["seed"] == 0


def test_barabasi_albert_uses_k5_start_and_has_expected_contract():
    graph = generate_barabasi_albert(seed=0)

    assert_basic_contract(graph)
    assert graph.graph["topology"] == "barabasi_albert"
    assert graph.graph["variant"] == "m2_k5"
    assert graph.graph["seed"] == 0
    assert graph.subgraph(range(5)).number_of_edges() == 10
