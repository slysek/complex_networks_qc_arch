"""Analysis and plotting helpers for project outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


RELATIONS = (
    ("swap_count", "average_shortest_path_length"),
    ("compiled_depth", "diameter"),
    ("swap_count", "c_dist"),
    ("compiled_depth", "lambda2"),
    ("r_2q", "average_clustering"),
)


def correlation_rows(mapping_df: pd.DataFrame, metrics_df: pd.DataFrame) -> list[dict[str, object]]:
    merged = mapping_df.merge(metrics_df, on="graph_id", suffixes=("_mapping", "_metric"))
    rows = []
    for y_column, x_column in RELATIONS:
        if y_column not in merged or x_column not in merged:
            continue
        for circuit_type, group in merged.groupby("circuit_type"):
            correlation = group[[x_column, y_column]].corr(method="pearson").iloc[0, 1]
            rows.append(
                {
                    "relation": f"{y_column}_vs_{x_column}",
                    "circuit_type": circuit_type,
                    "x_metric": x_column,
                    "y_metric": y_column,
                    "pearson_r": None if pd.isna(correlation) else float(correlation),
                    "sample_count": int(len(group)),
                }
            )
    return rows


def write_plots(
    metrics_df: pd.DataFrame,
    mapping_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
    output_dir: str | Path,
    degree_df: pd.DataFrame | None = None,
    path_df: pd.DataFrame | None = None,
) -> list[Path]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    summaries = [
        ("average_shortest_path_length", "Average shortest path"),
        ("diameter", "Diameter"),
        ("average_clustering", "Average clustering"),
        ("lambda2", "Algebraic connectivity lambda2"),
    ]
    for column, title in summaries:
        plt.figure(figsize=(8, 4))
        metrics_df.boxplot(column=column, by="topology", rot=25)
        plt.title(title)
        plt.suptitle("")
        plt.tight_layout()
        path = output_path / f"metric_{column}.png"
        plt.savefig(path, dpi=160)
        plt.close()
        paths.append(path)

    if degree_df is not None and not degree_df.empty:
        plt.figure(figsize=(8, 4))
        grouped = degree_df.groupby(["topology", "degree"], as_index=False)["probability"].mean()
        for topology, group in grouped.groupby("topology"):
            plt.plot(group["degree"], group["probability"], marker="o", label=topology)
        plt.xlabel("Degree k")
        plt.ylabel("Mean P(k)")
        plt.legend()
        plt.tight_layout()
        path = output_path / "degree_distribution_by_topology.png"
        plt.savefig(path, dpi=160)
        plt.close()
        paths.append(path)

    if path_df is not None and not path_df.empty:
        plt.figure(figsize=(8, 4))
        normalized = path_df.copy()
        totals = normalized.groupby("graph_id")["count"].transform("sum")
        normalized["probability"] = normalized["count"] / totals
        grouped = normalized.groupby(["topology", "path_length"], as_index=False)["probability"].mean()
        for topology, group in grouped.groupby("topology"):
            plt.plot(group["path_length"], group["probability"], marker="o", label=topology)
        plt.xlabel("Shortest path length")
        plt.ylabel("Mean probability")
        plt.legend()
        plt.tight_layout()
        path = output_path / "path_length_distribution_by_topology.png"
        plt.savefig(path, dpi=160)
        plt.close()
        paths.append(path)

    plt.figure(figsize=(8, 4))
    mapping_df.boxplot(column="swap_count", by=["circuit_type", "topology"], rot=80)
    plt.title("SWAP cost by circuit type and topology")
    plt.suptitle("")
    plt.tight_layout()
    path = output_path / "mapping_swap_count_by_circuit_topology.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths.append(path)

    plt.figure(figsize=(8, 4))
    grouped = (
        robustness_df.groupby(["strategy", "removed_fraction"], as_index=False)[
            "largest_component_fraction"
        ].mean()
    )
    for strategy, group in grouped.groupby("strategy"):
        plt.plot(group["removed_fraction"], group["largest_component_fraction"], marker="o", label=strategy)
    plt.xlabel("Removed fraction")
    plt.ylabel("Mean S(f)/N")
    plt.legend()
    plt.tight_layout()
    path = output_path / "robustness_mean_curves.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths.append(path)

    merged = mapping_df.merge(metrics_df, on="graph_id", suffixes=("_mapping", "_metric"))
    for y_column, x_column in RELATIONS:
        if y_column not in merged or x_column not in merged:
            continue
        plt.figure(figsize=(7, 5))
        for topology, group in merged.groupby("topology_mapping"):
            plt.scatter(group[x_column], group[y_column], s=18, alpha=0.55, label=topology)
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.legend(fontsize=7)
        plt.tight_layout()
        path = output_path / f"scatter_{y_column}_vs_{x_column}.png"
        plt.savefig(path, dpi=160)
        plt.close()
        paths.append(path)

    required_columns = {
        "average_shortest_path_length",
        "circuit_type",
        "graph_id",
        "swap_count",
        "topology_mapping",
    }
    if required_columns.issubset(merged.columns):
        preferred_circuits = ["random", "local_2d", "hub_spoke", "modular"]
        circuit_values = set(merged["circuit_type"].dropna().unique())
        circuit_types = [name for name in preferred_circuits if name in circuit_values]
        circuit_types.extend(sorted(circuit_values.difference(circuit_types)))

        preferred_topologies = [
            "regular_ring",
            "torus_2d",
            "erdos_renyi",
            "watts_strogatz",
            "barabasi_albert",
        ]
        topology_values = set(merged["topology_mapping"].dropna().unique())
        topologies = [name for name in preferred_topologies if name in topology_values]
        topologies.extend(sorted(topology_values.difference(topologies)))

        if circuit_types and topologies:
            n_columns = 2 if len(circuit_types) > 1 else 1
            n_rows = (len(circuit_types) + n_columns - 1) // n_columns
            fig, axes = plt.subplots(
                n_rows,
                n_columns,
                figsize=(12.8, 3.6 * n_rows),
                sharex=True,
                squeeze=False,
            )
            axes_list = list(axes.ravel())
            palette = plt.get_cmap("tab10").colors
            markers = ["o", "s", "^", "D", "P", "X", "v"]
            style_by_topology = {
                topology: (palette[index % len(palette)], markers[index % len(markers)])
                for index, topology in enumerate(topologies)
            }

            for ax, circuit_type in zip(axes_list, circuit_types):
                circuit_group = merged[merged["circuit_type"] == circuit_type]
                for topology in topologies:
                    topology_group = circuit_group[circuit_group["topology_mapping"] == topology]
                    if topology_group.empty:
                        continue
                    color, marker = style_by_topology[topology]
                    ax.scatter(
                        topology_group["average_shortest_path_length"],
                        topology_group["swap_count"],
                        s=8,
                        alpha=0.12,
                        color=color,
                        marker=marker,
                        linewidths=0,
                    )
                    unique_x = topology_group["average_shortest_path_length"].nunique()
                    if unique_x <= 3:
                        trend = (
                            topology_group.groupby("average_shortest_path_length", as_index=False)[
                                "swap_count"
                            ]
                            .median()
                            .sort_values("average_shortest_path_length")
                        )
                    else:
                        trend_group = topology_group.copy()
                        trend_group["_x_bin"] = pd.cut(
                            trend_group["average_shortest_path_length"],
                            bins=min(14, unique_x),
                            duplicates="drop",
                        )
                        trend = (
                            trend_group.groupby("_x_bin", observed=True)
                            .agg(
                                average_shortest_path_length=(
                                    "average_shortest_path_length",
                                    "median",
                                ),
                                swap_count=("swap_count", "median"),
                            )
                            .dropna()
                            .sort_values("average_shortest_path_length")
                        )
                    ax.plot(
                        trend["average_shortest_path_length"],
                        trend["swap_count"],
                        color=color,
                        label=topology,
                        linewidth=1.8,
                        marker=marker,
                        markersize=5.2,
                    )
                ax.set_title(circuit_type)
                ax.set_xlabel("average_shortest_path_length")
                ax.set_ylabel("swap_count")
                ax.grid(True, alpha=0.25)

            for ax in axes_list[len(circuit_types) :]:
                ax.set_visible(False)

            handles_by_label = {}
            for ax in axes_list[: len(circuit_types)]:
                handles, labels = ax.get_legend_handles_labels()
                handles_by_label.update(dict(zip(labels, handles)))
            if handles_by_label:
                fig.legend(
                    handles_by_label.values(),
                    handles_by_label.keys(),
                    loc="lower center",
                    ncol=min(len(handles_by_label), 5),
                    fontsize=8,
                    frameon=False,
                )
            fig.suptitle("SWAP count vs average shortest path by circuit type")
            fig.tight_layout(rect=(0, 0.08, 1, 0.96))
            path = output_path / "faceted_swap_count_vs_average_shortest_path_length.png"
            plt.savefig(path, dpi=180)
            plt.close()
            paths.append(path)
    return paths