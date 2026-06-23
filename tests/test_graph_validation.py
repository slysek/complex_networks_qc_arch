import networkx as nx

from src.graph_validation import validate_graph
from src.topologies import generate_regular_ring


def test_validate_graph_accepts_valid_ring():
    result = validate_graph(generate_regular_ring())

    assert result.is_valid
    assert result.node_count == 36
    assert result.edge_count == 72
    assert result.mean_degree == 4.0
    assert result.errors == ()


def test_validate_graph_reports_contract_failures():
    graph = nx.path_graph(4)

    result = validate_graph(graph)

    assert not result.is_valid
    assert "expected 36 nodes, got 4" in result.errors
    assert "expected 72 edges, got 3" in result.errors
