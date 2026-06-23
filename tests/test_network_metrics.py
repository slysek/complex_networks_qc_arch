import math

import networkx as nx

from src.network_metrics import (
    degree_distribution_rows,
    graph_metric_row,
    node_metric_rows,
    path_length_distribution_rows,
)


def test_graph_metric_row_reports_known_path_metrics():
    graph = nx.path_graph(4)
    graph.graph.update({"topology": "path", "variant": "n4", "seed": 7})

    row = graph_metric_row(graph)

    assert row["graph_id"] == "path_n4_seed7"
    assert row["node_count"] == 4
    assert row["edge_count"] == 3
    assert row["mean_degree"] == 1.5
    assert row["min_degree"] == 1
    assert row["max_degree"] == 2
    assert math.isclose(row["average_shortest_path_length"], 10 / 6)
    assert row["diameter"] == 3
    assert row["radius"] == 2
    assert row["triangle_count"] == 0


def test_degree_distribution_rows_sum_to_one():
    graph = nx.path_graph(4)
    graph.graph.update({"topology": "path", "variant": "n4"})

    rows = degree_distribution_rows(graph)

    assert rows == [
        {
            "graph_id": "path_n4",
            "topology": "path",
            "variant": "n4",
            "seed": None,
            "degree": 1,
            "count": 2,
            "probability": 0.5,
        },
        {
            "graph_id": "path_n4",
            "topology": "path",
            "variant": "n4",
            "seed": None,
            "degree": 2,
            "count": 2,
            "probability": 0.5,
        },
    ]
    assert sum(row["probability"] for row in rows) == 1.0


def test_path_length_distribution_counts_unordered_pairs():
    graph = nx.path_graph(4)
    graph.graph.update({"topology": "path", "variant": "n4"})

    rows = path_length_distribution_rows(graph)

    assert [(row["path_length"], row["count"]) for row in rows] == [(1, 3), (2, 2), (3, 1)]
    assert sum(row["count"] for row in rows) == 6


def test_node_metric_rows_include_centralities_and_clustering():
    graph = nx.cycle_graph(4)
    graph.graph.update({"topology": "cycle", "variant": "n4"})

    rows = node_metric_rows(graph)

    assert len(rows) == 4
    assert {row["degree"] for row in rows} == {2}
    assert {row["local_clustering"] for row in rows} == {0}
    assert all("betweenness_centrality" in row for row in rows)
    assert all("closeness_centrality" in row for row in rows)
