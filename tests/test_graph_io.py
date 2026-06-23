from src.graph_io import graph_filename, load_graphml, save_graphml
from src.topologies import generate_regular_ring


def test_graph_filename_uses_project_pattern_without_seed():
    graph = generate_regular_ring()

    assert graph_filename(graph) == "regular_ring_k4_graph.graphml"


def test_graphml_round_trip_preserves_size(tmp_path):
    graph = generate_regular_ring()

    path = save_graphml(graph, tmp_path)
    loaded = load_graphml(path)

    assert path.name == "regular_ring_k4_graph.graphml"
    assert loaded.number_of_nodes() == graph.number_of_nodes()
    assert loaded.number_of_edges() == graph.number_of_edges()
    assert set(loaded.nodes()) == set(graph.nodes())
