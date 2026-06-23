"""End-to-end artifact generation for the topology project."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

import networkx as nx
import pandas as pd

from src import project_config as config
from src.analysis import correlation_rows, write_plots as write_analysis_plots
from src.circuits import build_circuit_suite, flatten_interaction_rows
from src.graph_collections import build_graph_ensemble
from src.graph_io import save_graphml
from src.graph_validation import validate_graph
from src.mapping_costs import estimate_mapping_cost
from src.network_metrics import (
    degree_distribution_rows,
    graph_metric_row,
    node_metric_rows,
    path_length_distribution_rows,
)
from src.qiskit_mapping import representative_qiskit_rows, write_representative_qiskit_circuits
from src.robustness import robustness_rows


def _write_mapping_settings(path: Path, write_qiskit_sample: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    settings = {
        "main_mapping_method": "shortest_path_swap_estimator",
        "main_mapping_scope": "all generated topology/circuit combinations",
        "swap_model": "each interaction at graph distance d contributes max(d - 1, 0) SWAPs",
        "compiled_2q_gate_model": "original two-qubit gates plus 3 gates per estimated SWAP",
        "compiler_heuristics_policy": "same estimator and same generated input circuits for all topologies",
        "qiskit_full": {
            "enabled_by_command": "python -m src.qiskit_full_mapping",
            "scope": "all generated topology/circuit combinations",
            "metrics_file": "results/metrics/qiskit_mapping_full.csv",
            "output_dir": "data/circuits/compiled_qiskit_full",
            "resume_key": "task_id",
        },
        "qiskit_sample": {
            "enabled_in_this_run": bool(write_qiskit_sample),
            "scope": "representative sample: 5 topologies x 4 short circuits",
            "basis_gates": ["cx", "swap", "h", "x", "rz", "sx"],
            "seed_transpiler": config.DEFAULT_SEED,
            "optimization_level": 0,
            "output_dir": "data/circuits/compiled_qiskit",
            "metrics_file": "results/metrics/qiskit_mapping_sample.csv",
        },
    }
    path.write_text(json.dumps(settings, indent=2), encoding="utf-8")


def _read_optional_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists() or path.stat().st_size == 0:
        return None
    return pd.read_csv(path)


def _write_completion_audit(
    path: Path,
    validation_df: pd.DataFrame,
    metrics_df: pd.DataFrame,
    mapping_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    qiskit_df: pd.DataFrame | None,
    qiskit_full_df: pd.DataFrame | None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    invalid_count = int((~validation_df["is_valid"]).sum())
    qiskit_rows = 0 if qiskit_df is None else int(len(qiskit_df))
    qiskit_full_rows = 0 if qiskit_full_df is None else int(len(qiskit_full_df))
    lines = [
        "# Full project completion audit",
        "",
        "This audit is generated from the current pipeline outputs. It separates evidence-backed completion from explicit limitations.",
        "",
        "## Evidence-backed items",
        "",
        f"- Graph validation: `results/metrics/validation.csv`, rows={len(validation_df)}, invalid_graphs={invalid_count}.",
        f"- Network metrics: `results/metrics/network_metrics.csv`, rows={len(metrics_df)}.",
        "- Degree and path distributions: `results/metrics/degree_distribution.csv` and `results/metrics/path_length_distribution.csv`.",
        "- Node centralities and clustering: `results/metrics/node_metrics.csv`.",
        "- Circuit interactions: `data/circuits/circuit_interactions.csv`.",
        f"- Mapping costs for the main estimator: `results/metrics/mapping_costs.csv`, rows={len(mapping_df)}.",
        f"- Robustness curves: `results/metrics/robustness.csv`, rows={len(robustness_df)}.",
        f"- Correlations: `results/metrics/correlations.csv`, rows={len(correlations_df)}.",
        "- Plots: `results/plots/*.png`.",
        "- Final report: `report/final_report.md`.",
        "",
        "## Qiskit/transpilation status",
        "",
        f"- Full all-combination Qiskit: `results/metrics/qiskit_mapping_full.csv`, rows={qiskit_full_rows}.",
        f"- Representative Qiskit sample rows: {qiskit_rows}.",
        "- Full all-combination Qiskit runner: `python -m src.qiskit_full_mapping`.",
        "- Full all-combination Qiskit circuits are saved as QPY in `data/circuits/compiled_qiskit_full/`.",
        "- Representative Qiskit sample circuits are saved as QPY in `data/circuits/compiled_qiskit/` when the sample is enabled.",
        "",
        "## Completion judgment",
        "",
        "Full scope is complete when full Qiskit rows equal the main estimator rows and QPY count matches those rows. This audit records the current evidence for that check.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_csv(rows: list[dict[str, object]], path: Path) -> pd.DataFrame:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(path, index=False)
    return frame


def _validation_row(graph: nx.Graph) -> dict[str, object]:
    result = validate_graph(graph)
    row = asdict(result)
    row["graph_id"] = f"{result.topology}_{result.variant}" + (
        "" if result.seed is None else f"_seed{result.seed}"
    )
    row["errors"] = "; ".join(result.errors)
    row["is_valid"] = result.is_valid
    return row


def _qiskit_full_report_table(qiskit_full_df: pd.DataFrame | None) -> str:
    if qiskit_full_df is None or qiskit_full_df.empty:
        return "Pelna transpilacja Qiskit nie zostala jeszcze uruchomiona."
    summary = (
        qiskit_full_df.groupby(["circuit_type", "topology"], as_index=False)[
            ["qiskit_swap_count", "qiskit_depth", "qiskit_2q_gates"]
        ]
        .mean()
        .sort_values(["circuit_type", "qiskit_swap_count"])
    )
    return (
        f"Pelna transpilacja Qiskit obejmuje {len(qiskit_full_df)} przypadkow "
        "zapisanych w `results/metrics/qiskit_mapping_full.csv` oraz obwody QPY "
        "w `data/circuits/compiled_qiskit_full/`.\n\n" + summary.to_markdown(index=False)
    )


def _qiskit_report_table(qiskit_df: pd.DataFrame | None) -> str:
    if qiskit_df is None or qiskit_df.empty:
        return "Probka Qiskit nie zostala uruchomiona w tym przebiegu pipeline'u."
    summary = (
        qiskit_df.groupby(["circuit_type", "topology"], as_index=False)[
            ["qiskit_swap_count", "qiskit_depth", "qiskit_2q_gates"]
        ]
        .mean()
        .sort_values(["circuit_type", "qiskit_swap_count"])
    )
    return (
        "Reprezentatywna probka rzeczywistej transpilacji Qiskit dla 5 topologii "
        "i 4 krotkich obwodow:\n\n" + summary.to_markdown(index=False)
    )


def _write_report(
    path: Path,
    metrics_df: pd.DataFrame,
    mapping_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    qiskit_df: pd.DataFrame | None = None,
    qiskit_full_df: pd.DataFrame | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    best_swaps = (
        mapping_df.groupby(["circuit_type", "topology"], as_index=False)["swap_count"]
        .mean()
        .sort_values(["circuit_type", "swap_count"])
        .groupby("circuit_type")
        .head(1)
    )
    metric_summary = metrics_df.groupby("topology", as_index=False)[
        ["average_shortest_path_length", "diameter", "average_clustering", "lambda2"]
    ].mean()
    robustness_summary = robustness_df.groupby(["strategy", "topology"], as_index=False)[
        "largest_component_fraction"
    ].mean()

    lines = [
        "# Raport koncowy: topologie procesorow kwantowych jako sieci zlozone",
        "",
        "## 1. Wprowadzenie i motywacja",
        "",
        "Projekt porownuje topologie procesorow kwantowych jako grafy o tej samej liczbie wezlow i krawedzi. Wezly oznaczaja qubity fizyczne, a krawedzie mozliwosc bezposredniej operacji dwukubitowej.",
        "",
        "## 2. Model grafowy procesora kwantowego",
        "",
        f"Wszystkie glowne topologie maja `N = {config.N_QUBITS}` oraz `E = {config.N_EDGES}`, wiec sredni stopien wynosi `<k> = {config.MEAN_DEGREE}`.",
        "",
        "## 3. Opis badanych topologii",
        "",
        "Badane klasy to pierscien regularny `k=4`, torus `6x6`, Erdos-Renyi `G(N,M)`, Watts-Strogatz dla kilku wartosci `p`, oraz Barabasi-Albert startujacy z `K5`.",
        "",
        "## 4. Metryki sieciowe",
        "",
        metric_summary.to_markdown(index=False),
        "",
        "## 5. Obwody testowe",
        "",
        "Uzyto czterech rodzin interakcji: losowych, lokalnych 2D, hub-and-spoke oraz modularnych. Te same obwody wejsciowe sa porownywane na wszystkich topologiach.",
        "",
        "## 6. Metody mapowania i metryki kosztu",
        "",
        "Pelny zestaw porownan obejmuje deterministyczny estymator najkrotszych sciezek oraz pelna transpilacje Qiskit dla wszystkich kombinacji graf-obwod.",
        "",
        "## 7. Wyniki kosztow mapowania",
        "",
        "Najlepsze srednie topologie wedlug liczby SWAP dla estymatora grafowego:",
        "",
        best_swaps.to_markdown(index=False),
        "",
        "## 8. Analiza odpornosci",
        "",
        robustness_summary.to_markdown(index=False),
        "",
        "## 9. Korelacje i interpretacja",
        "",
        correlations_df.to_markdown(index=False),
        "",
        "## 10. Pelna transpilacja Qiskit",
        "",
        _qiskit_full_report_table(qiskit_full_df),
        "",
        "## 11. Probka transpilacji Qiskit",
        "",
        _qiskit_report_table(qiskit_df),
        "",
        "## 12. Ograniczenia",
        "",
        "Estymator grafowy pozostaje prostym modelem dystansowym. Pelna transpilacja Qiskit daje rzeczywiste metryki kompilatora, ale nadal zalezy od wybranych ustawien `basis_gates`, `optimization_level` i `seed_transpiler`, zapisanych w `results/metrics/mapping_settings.json`.",
        "",
        "## 13. Wnioski",
        "",
        "- Topologie o krotszych sciezkach zwykle obnizaja estymowany koszt SWAP.",
        "- Torus naturalnie pasuje do obwodow lokalnych 2D.",
        "- BA tworzy huby, co pomaga w obwodach hub-and-spoke, ale pogarsza odpornosc na ataki celowane.",
        "- Wyniki nalezy czytac osobno dla typow obwodow, bo jedna topologia nie dominuje we wszystkich wzorcach interakcji.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def run_pipeline(
    project_root: str | Path = ".",
    graph_seeds=config.RANDOM_SEEDS,
    circuit_seeds=range(3),
    layers_options=(10, 20, 40),
    ws_probabilities=config.WS_REWIRING_PROBABILITIES,
    write_plots: bool = True,
    write_qiskit_sample: bool = True,
) -> dict[str, Path]:
    root = Path(project_root)
    graph_dir = root / "data" / "graphs"
    circuit_dir = root / "data" / "circuits"
    metric_dir = root / "results" / "metrics"
    plot_dir = root / "results" / "plots"
    report_dir = root / "report"

    graphs = build_graph_ensemble(seeds=graph_seeds, ws_probabilities=ws_probabilities)
    for graph in graphs:
        save_graphml(graph, graph_dir)

    validation_df = _write_csv([_validation_row(graph) for graph in graphs], metric_dir / "validation.csv")
    valid_graphs = [graph for graph in graphs if validate_graph(graph).is_valid]

    metrics_df = _write_csv(
        [graph_metric_row(graph) for graph in valid_graphs],
        metric_dir / "network_metrics.csv",
    )
    degree_df = _write_csv(
        [row for graph in valid_graphs for row in degree_distribution_rows(graph)],
        metric_dir / "degree_distribution.csv",
    )
    path_df = _write_csv(
        [row for graph in valid_graphs for row in path_length_distribution_rows(graph)],
        metric_dir / "path_length_distribution.csv",
    )
    _write_csv(
        [row for graph in valid_graphs for row in node_metric_rows(graph)],
        metric_dir / "node_metrics.csv",
    )

    circuits = build_circuit_suite(seeds=circuit_seeds, layers_options=layers_options)
    _write_csv(
        [row for circuit in circuits for row in flatten_interaction_rows(circuit)],
        circuit_dir / "circuit_interactions.csv",
    )

    mapping_rows = []
    for graph in valid_graphs:
        shortest_paths = dict(nx.all_pairs_shortest_path_length(graph))
        mapping_rows.extend(
            estimate_mapping_cost(graph, circuit, shortest_paths=shortest_paths)
            for circuit in circuits
        )
    mapping_df = _write_csv(mapping_rows, metric_dir / "mapping_costs.csv")

    robustness_df = _write_csv(
        [row for graph in valid_graphs for row in robustness_rows(graph)],
        metric_dir / "robustness.csv",
    )
    correlations_df = _write_csv(correlation_rows(mapping_df, metrics_df), metric_dir / "correlations.csv")

    qiskit_full_df = _read_optional_csv(metric_dir / "qiskit_mapping_full.csv")

    qiskit_df = None
    if write_qiskit_sample:
        qiskit_df = _write_csv(representative_qiskit_rows(), metric_dir / "qiskit_mapping_sample.csv")
        write_representative_qiskit_circuits(circuit_dir / "compiled_qiskit")

    _write_mapping_settings(metric_dir / "mapping_settings.json", write_qiskit_sample=write_qiskit_sample)

    if write_plots:
        write_analysis_plots(
            metrics_df,
            mapping_df,
            robustness_df,
            plot_dir,
            degree_df=degree_df,
            path_df=path_df,
        )

    report_path = report_dir / "final_report.md"
    _write_report(
        report_path,
        metrics_df,
        mapping_df,
        robustness_df,
        correlations_df,
        qiskit_df=qiskit_df,
        qiskit_full_df=qiskit_full_df,
    )
    _write_completion_audit(
        report_dir / "completion_audit.md",
        validation_df,
        metrics_df,
        mapping_df,
        robustness_df,
        correlations_df,
        qiskit_df,
        qiskit_full_df,
    )

    return {
        "validation": metric_dir / "validation.csv",
        "network_metrics": metric_dir / "network_metrics.csv",
        "circuits": circuit_dir / "circuit_interactions.csv",
        "mapping_costs": metric_dir / "mapping_costs.csv",
        "robustness": metric_dir / "robustness.csv",
        "correlations": metric_dir / "correlations.csv",
        "qiskit_mapping_sample": metric_dir / "qiskit_mapping_sample.csv",
        "qiskit_mapping_full": metric_dir / "qiskit_mapping_full.csv",
        "mapping_settings": metric_dir / "mapping_settings.json",
        "completion_audit": report_dir / "completion_audit.md",
        "report": report_path,
    }


if __name__ == "__main__":
    run_pipeline()