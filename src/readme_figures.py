"""Figures for README.md, built from the full Qiskit results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from src import project_config as config
from src.topologies import (
    generate_barabasi_albert,
    generate_erdos_renyi,
    generate_regular_ring,
    generate_torus_2d,
    generate_watts_strogatz,
)


TOPOLOGY_LABELS = {
    "regular_ring": "Ring",
    "torus_2d": "Torus 2D",
    "watts_strogatz": "Watts-Strogatz",
    "erdos_renyi": "Erdős-Rényi",
    "barabasi_albert": "Barabási-Albert",
}
CIRCUIT_LABELS = {
    "local_2d": "grid neighbours",
    "hub_spoke": "one qubit with all others",
    "modular": "4 groups of 9 qubits",
    "random": "any pair",
}
COST_LABELS = {"qiskit_swap_count": "SWAPs added", "qiskit_depth": "Circuit depth"}
WS_VARIANT = "p0.1"

BLUE, GRAY, INK, MUTED = "#257de0", "#c2c2c2", "#191919", "#666666"
DPI = 200


def _torus_segments(graph: nx.Graph, side: int = 6) -> list[tuple[list[float], list[float]]]:
    """Return line segments. Each wraparound edge becomes two short stubs."""
    segments = []
    for u, v in graph.edges:
        (x1, y1), (x2, y2) = sorted((divmod(u, side), divmod(v, side)))
        if abs(x1 - x2) + abs(y1 - y2) == 1:
            segments.append(([x1, x2], [y1, y2]))
        elif x1 != x2:
            segments += [([x1, x1 - 0.5], [y1, y1]), ([x2, x2 + 0.5], [y2, y2])]
        else:
            segments += [([x1, x1], [y1, y1 - 0.5]), ([x2, x2], [y2, y2 + 0.5])]
    return segments


def _ring_positions(graph: nx.Graph) -> dict[int, tuple[float, float]]:
    """Put odd nodes on a smaller circle, so that the links between neighbours are visible."""
    circle = nx.circular_layout(graph)
    return {node: circle[node] * (0.76 if node % 2 else 1) for node in graph}


def _draw_network(ax: plt.Axes, graph: nx.Graph) -> None:
    topology = graph.graph["topology"]
    if topology == "torus_2d":
        positions = {node: divmod(node, 6) for node in graph}
        for xs, ys in _torus_segments(graph):
            ax.plot(xs, ys, color=GRAY, linewidth=1.1, zorder=0)
    else:
        on_circle = topology in ("regular_ring", "watts_strogatz")
        positions = _ring_positions(graph) if on_circle else nx.kamada_kawai_layout(graph)
        nx.draw_networkx_edges(graph, positions, ax=ax, edge_color=GRAY, width=1.1)
    nx.draw_networkx_nodes(
        graph,
        positions,
        ax=ax,
        node_size=[18 * graph.degree[node] for node in graph],
        node_color=BLUE,
        edgecolors="white",
        linewidths=1,
    )


def plot_topologies(output_dir: Path) -> Path:
    seed = config.DEFAULT_SEED
    graphs = [
        generate_regular_ring(),
        generate_torus_2d(),
        generate_watts_strogatz(seed, 0.1),
        generate_erdos_renyi(seed),
        generate_barabasi_albert(seed),
    ]
    fig, axes = plt.subplots(1, len(graphs), figsize=(13, 3.5))
    for ax, graph in zip(axes, graphs):
        _draw_network(ax, graph)
        ax.set_title(
            TOPOLOGY_LABELS[graph.graph["topology"]], fontsize=14, fontweight="bold", color=INK
        )
        ax.text(
            0.5,
            -0.02,
            f"most links on a qubit: {max(degree for _, degree in graph.degree)}\n"
            f"mean distance: {nx.average_shortest_path_length(graph):.1f}",
            transform=ax.transAxes,
            ha="center",
            va="top",
            fontsize=11.5,
            color=MUTED,
        )
        ax.set_aspect("equal", adjustable="datalim")
        ax.margins(0.08)
        ax.axis("off")
    fig.tight_layout()
    return _save(fig, output_dir / "topologies.png")


def mean_costs(qiskit_df: pd.DataFrame) -> pd.DataFrame:
    """Return the mean cost for each circuit type and topology (Watts-Strogatz: p=0.1 only)."""
    kept = qiskit_df[
        (qiskit_df["topology"] != "watts_strogatz") | (qiskit_df["variant"] == WS_VARIANT)
    ]
    return kept.groupby(["circuit_type", "topology"])[list(COST_LABELS)].mean()


def _draw_bars(ax: plt.Axes, values: pd.Series) -> None:
    best = values.min()
    ax.barh(
        [TOPOLOGY_LABELS[topology] for topology in values.index],
        values,
        height=0.62,
        color=[BLUE if value == best else GRAY for value in values],
    )
    for index, value in enumerate(values):
        ax.annotate(
            f"{value:.0f}",
            (value, index),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            fontsize=12,
            color=INK,
            fontweight="bold" if value == best else "normal",
        )
    ax.set_xlim(0, values.max() * 1.22)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, labelsize=12.5, labelcolor=INK)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color(GRAY)


def plot_mapping_cost(qiskit_df: pd.DataFrame, output_dir: Path) -> Path:
    costs = mean_costs(qiskit_df)
    fig, axes = plt.subplots(len(COST_LABELS), len(CIRCUIT_LABELS), figsize=(13, 6), sharey=True)
    for row, (metric, metric_label) in zip(axes, COST_LABELS.items()):
        for ax, circuit in zip(row, CIRCUIT_LABELS):
            _draw_bars(ax, costs.loc[circuit, metric].reindex(list(TOPOLOGY_LABELS)))
        row[0].set_ylabel(metric_label, fontsize=14, fontweight="bold", color=INK, labelpad=12)
    for ax, (circuit, description) in zip(axes[0], CIRCUIT_LABELS.items()):
        ax.set_title(f"{circuit}\n", fontsize=14, fontweight="bold", color=INK)
        ax.text(
            0.5, 1.04, description, transform=ax.transAxes, ha="center", fontsize=11.5, color=MUTED
        )
    axes[0, 0].invert_yaxis()
    fig.tight_layout(h_pad=2.5)
    return _save(fig, output_dir / "mapping_cost.png")


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    return path


if __name__ == "__main__":
    results = pd.read_csv("results/metrics/qiskit_mapping_full.csv")
    print(plot_topologies(Path("assets")))
    print(plot_mapping_cost(results, Path("assets")))
