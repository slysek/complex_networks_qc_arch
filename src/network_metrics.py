"""Network metric calculations for topology experiments."""

from __future__ import annotations

from collections import Counter
from math import isnan

import networkx as nx
import numpy as np

from src.identifiers import graph_id


def _base_graph_fields(graph: nx.Graph) -> dict[str, object]:
    return {
        "graph_id": graph_id(graph),
        "topology": graph.graph.get("topology", "unknown"),
        "variant": graph.graph.get("variant", "unknown"),
        "seed": graph.graph.get("seed"),
    }


def _safe_float(value: float) -> float | None:
    return None if isnan(float(value)) else float(value)


def graph_metric_row(graph: nx.Graph) -> dict[str, object]:
    degrees = dict(graph.degree())
    degree_values = np.array(list(degrees.values()), dtype=float)
    laplacian = nx.laplacian_matrix(graph).toarray()
    eigenvalues = np.linalg.eigvalsh(laplacian)
    triangles = nx.triangles(graph)
    degree_variance = float(degree_values.var())
    degree_assortativity = (
        None
        if degree_variance == 0.0
        else _safe_float(nx.degree_assortativity_coefficient(graph))
    )

    row = _base_graph_fields(graph)
    row.update(
        {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "mean_degree": float(degree_values.mean()),
            "degree_variance": degree_variance,
            "min_degree": int(degree_values.min()),
            "max_degree": int(degree_values.max()),
            "average_shortest_path_length": float(nx.average_shortest_path_length(graph)),
            "diameter": int(nx.diameter(graph)),
            "radius": int(nx.radius(graph)),
            "average_clustering": float(nx.average_clustering(graph)),
            "triangle_count": int(sum(triangles.values()) // 3),
            "degree_assortativity": degree_assortativity,
            "lambda2": float(eigenvalues[1]) if len(eigenvalues) > 1 else 0.0,
            "laplacian_largest_eigenvalue": float(eigenvalues[-1]) if len(eigenvalues) else 0.0,
        }
    )
    return row


def degree_distribution_rows(graph: nx.Graph) -> list[dict[str, object]]:
    base = _base_graph_fields(graph)
    degree_counts = Counter(dict(graph.degree()).values())
    node_count = graph.number_of_nodes()
    rows = []
    for degree, count in sorted(degree_counts.items()):
        rows.append(
            {
                **base,
                "degree": int(degree),
                "count": int(count),
                "probability": count / node_count,
            }
        )
    return rows


def path_length_distribution_rows(graph: nx.Graph) -> list[dict[str, object]]:
    base = _base_graph_fields(graph)
    counts: Counter[int] = Counter()
    lengths = dict(nx.all_pairs_shortest_path_length(graph))

    for source in graph.nodes:
        for target, distance in lengths[source].items():
            if source < target:
                counts[int(distance)] += 1

    return [
        {**base, "path_length": distance, "count": count}
        for distance, count in sorted(counts.items())
    ]


def node_metric_rows(graph: nx.Graph) -> list[dict[str, object]]:
    base = _base_graph_fields(graph)
    clustering = nx.clustering(graph)
    degree_centrality = nx.degree_centrality(graph)
    betweenness = nx.betweenness_centrality(graph)
    closeness = nx.closeness_centrality(graph)
    try:
        eigenvector = nx.eigenvector_centrality_numpy(graph)
    except Exception:
        eigenvector = {node: None for node in graph.nodes}

    rows = []
    for node, degree in graph.degree():
        rows.append(
            {
                **base,
                "node": int(node),
                "degree": int(degree),
                "local_clustering": float(clustering[node]),
                "degree_centrality": float(degree_centrality[node]),
                "betweenness_centrality": float(betweenness[node]),
                "closeness_centrality": float(closeness[node]),
                "eigenvector_centrality": (
                    None if eigenvector[node] is None else float(eigenvector[node])
                ),
            }
        )
    return rows
