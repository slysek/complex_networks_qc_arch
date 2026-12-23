import pandas as pd

from src.readme_figures import (
    CIRCUIT_LABELS,
    TOPOLOGY_LABELS,
    _torus_segments,
    mean_costs,
    plot_mapping_cost,
    plot_topologies,
)
from src.topologies import generate_torus_2d


def _results(ws_variants=("p0.1",)):
    return pd.DataFrame(
        [
            {
                "circuit_type": circuit,
                "topology": topology,
                "variant": variant,
                "qiskit_swap_count": 10 if variant == "p0.1" else 1000,
                "qiskit_depth": 5,
            }
            for circuit in CIRCUIT_LABELS
            for topology in TOPOLOGY_LABELS
            for variant in (ws_variants if topology == "watts_strogatz" else ("p0.1",))
        ]
    )


def test_mean_costs_uses_only_ws_p01():
    costs = mean_costs(_results(ws_variants=("p0.1", "p1")))

    assert costs.loc[("random", "watts_strogatz"), "qiskit_swap_count"] == 10


def test_torus_segments_draw_wraparound_edges_as_two_stubs():
    segments = _torus_segments(generate_torus_2d())

    # 60 grid edges + 12 wraparound edges, each drawn as 2 stubs.
    assert len(segments) == 60 + 2 * 12
    assert all(abs(xs[0] - xs[1]) + abs(ys[0] - ys[1]) <= 1 for xs, ys in segments)


def test_figures_are_written(tmp_path):
    assert plot_topologies(tmp_path).stat().st_size > 0
    assert plot_mapping_cost(_results(), tmp_path).stat().st_size > 0
