"""Graph ensemble construction for the full project pipeline."""

from __future__ import annotations

import networkx as nx

from src import project_config as config
from src.topologies import (
    generate_barabasi_albert,
    generate_erdos_renyi,
    generate_regular_ring,
    generate_torus_2d,
    generate_watts_strogatz,
)


def build_graph_ensemble(
    seeds=config.RANDOM_SEEDS,
    ws_probabilities=config.WS_REWIRING_PROBABILITIES,
) -> list[nx.Graph]:
    graphs: list[nx.Graph] = [generate_regular_ring(), generate_torus_2d()]
    for seed in seeds:
        graphs.append(generate_erdos_renyi(seed=seed))
        for probability in ws_probabilities:
            graphs.append(generate_watts_strogatz(seed=seed, rewiring_probability=probability))
        graphs.append(generate_barabasi_albert(seed=seed))
    return graphs
