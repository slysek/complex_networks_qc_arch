import pandas as pd

from src.analysis import write_plots


def test_write_plots_creates_relation_scatter_plots(tmp_path):
    metrics_df = pd.DataFrame(
        [
            {
                "graph_id": "g1",
                "topology": "a",
                "average_shortest_path_length": 1.0,
                "diameter": 2,
                "average_clustering": 0.1,
                "lambda2": 0.5,
            },
            {
                "graph_id": "g2",
                "topology": "b",
                "average_shortest_path_length": 2.0,
                "diameter": 3,
                "average_clustering": 0.2,
                "lambda2": 0.8,
            },
        ]
    )
    mapping_df = pd.DataFrame(
        [
            {
                "graph_id": "g1",
                "topology": "a",
                "circuit_type": "random",
                "swap_count": 2,
                "compiled_depth": 3,
                "c_dist": 2,
                "r_2q": 1.5,
            },
            {
                "graph_id": "g2",
                "topology": "b",
                "circuit_type": "random",
                "swap_count": 4,
                "compiled_depth": 5,
                "c_dist": 4,
                "r_2q": 2.0,
            },
        ]
    )
    robustness_df = pd.DataFrame(
        [
            {
                "strategy": "random_failure",
                "removed_fraction": 0.0,
                "largest_component_fraction": 1.0,
            }
        ]
    )

    paths = write_plots(metrics_df, mapping_df, robustness_df, tmp_path)

    assert tmp_path.joinpath("scatter_swap_count_vs_average_shortest_path_length.png").exists()
    assert tmp_path.joinpath("faceted_swap_count_vs_average_shortest_path_length.png").exists()
    assert tmp_path.joinpath("scatter_swap_count_vs_c_dist.png").exists()
    assert all(path.stat().st_size > 0 for path in paths)