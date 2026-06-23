from pathlib import Path

from src.graph_collections import build_graph_ensemble
from src.pipeline import run_pipeline


def test_build_graph_ensemble_counts_all_planned_topologies():
    graphs = build_graph_ensemble(seeds=range(2), ws_probabilities=(0.1, 0.3))

    assert len(graphs) == 10
    assert sum(graph.graph["topology"] == "regular_ring" for graph in graphs) == 1
    assert sum(graph.graph["topology"] == "torus_2d" for graph in graphs) == 1
    assert sum(graph.graph["topology"] == "erdos_renyi" for graph in graphs) == 2
    assert sum(graph.graph["topology"] == "watts_strogatz" for graph in graphs) == 4
    assert sum(graph.graph["topology"] == "barabasi_albert" for graph in graphs) == 2


def test_run_pipeline_writes_core_artifacts(tmp_path):
    run_pipeline(
        project_root=tmp_path,
        graph_seeds=range(1),
        circuit_seeds=range(1),
        layers_options=(2,),
        ws_probabilities=(0.1,),
        write_plots=False,
        write_qiskit_sample=False,
    )

    expected = [
        "results/metrics/validation.csv",
        "results/metrics/network_metrics.csv",
        "results/metrics/degree_distribution.csv",
        "results/metrics/path_length_distribution.csv",
        "results/metrics/node_metrics.csv",
        "data/circuits/circuit_interactions.csv",
        "results/metrics/mapping_costs.csv",
        "results/metrics/robustness.csv",
        "results/metrics/correlations.csv",
        "report/final_report.md",
    ]
    for relative_path in expected:
        path = Path(tmp_path) / relative_path
        assert path.exists()
        assert path.stat().st_size > 0
