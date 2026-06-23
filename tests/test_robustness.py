import networkx as nx

from src.robustness import largest_component_fraction, robustness_rows


def test_largest_component_fraction_without_removals_is_one():
    graph = nx.path_graph(5)

    assert largest_component_fraction(graph, []) == 1.0


def test_largest_component_fraction_after_removing_middle_node():
    graph = nx.path_graph(5)

    assert largest_component_fraction(graph, [2]) == 2 / 5


def test_robustness_rows_include_random_and_targeted_strategies():
    graph = nx.star_graph(4)
    graph.graph.update({"topology": "star", "variant": "n5"})

    rows = robustness_rows(graph, fractions=(0.0, 0.2), seed=0)

    strategies = {row["strategy"] for row in rows}
    assert strategies == {"random_failure", "degree_attack", "betweenness_attack"}
    assert all(row["largest_component_fraction"] <= 1.0 for row in rows)
    degree_attack = [
        row
        for row in rows
        if row["strategy"] == "degree_attack" and row["removed_fraction"] == 0.2
    ][0]
    assert degree_attack["removed_count"] == 1
    assert degree_attack["largest_component_fraction"] == 0.2
