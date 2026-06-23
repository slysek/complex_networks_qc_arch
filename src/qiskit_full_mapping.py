"""Resumable full Qiskit transpilation over graph/circuit combinations."""

from __future__ import annotations

import csv
from pathlib import Path
from time import perf_counter
from typing import Iterable

import networkx as nx

from src import project_config as config
from src.circuits import InteractionCircuit, build_circuit_suite
from src.graph_collections import build_graph_ensemble
from src.identifiers import graph_id
from src.qiskit_mapping import (
    representative_qiskit_rows,
    transpile_interaction_circuit,
    transpiled_circuit_filename,
)
try:
    from qiskit import qpy
except Exception:  # pragma: no cover - import failure is surfaced by transpilation tests.
    qpy = None


FULL_QISKIT_FIELDNAMES = [
    "task_id",
    "graph_id",
    "topology",
    "variant",
    "graph_seed",
    "circuit_id",
    "circuit_type",
    "circuit_seed",
    "layers",
    "qiskit_depth",
    "qiskit_2q_gates",
    "qiskit_swap_count",
    "qiskit_r_depth",
    "qiskit_r_2q",
    "seed_transpiler",
    "optimization_level",
    "qpy_file",
    "elapsed_seconds",
]


def qiskit_task_id(graph: nx.Graph, circuit: InteractionCircuit) -> str:
    return f"{graph_id(graph)}__{circuit.circuit_id}"


def _two_qubit_gate_count(operations: dict[str, int]) -> int:
    return int(sum(operations.get(name, 0) for name in ("cx", "cz", "ecr", "swap")))


def _existing_task_ids(metrics_path: Path) -> set[str]:
    if not metrics_path.exists() or metrics_path.stat().st_size == 0:
        return set()
    with metrics_path.open(newline="", encoding="utf-8") as handle:
        return {row["task_id"] for row in csv.DictReader(handle) if row.get("task_id")}


def _append_row(metrics_path: Path, row: dict[str, object]) -> None:
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not metrics_path.exists() or metrics_path.stat().st_size == 0
    with metrics_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FULL_QISKIT_FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def _write_compiled_qpy(compiled, path: Path) -> None:
    if qpy is None:
        raise RuntimeError("qiskit.qpy is not available in this Qiskit installation")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        qpy.dump(compiled, handle)


def transpile_case_row(
    graph: nx.Graph,
    circuit: InteractionCircuit,
    qpy_dir: Path,
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
) -> dict[str, object]:
    started = perf_counter()
    compiled = transpile_interaction_circuit(
        graph,
        circuit,
        seed_transpiler=seed_transpiler,
        optimization_level=optimization_level,
    )
    elapsed = perf_counter() - started
    operations = dict(compiled.count_ops())
    qpy_path = qpy_dir / transpiled_circuit_filename(graph, circuit)
    _write_compiled_qpy(compiled, qpy_path)

    qiskit_depth = int(compiled.depth())
    qiskit_2q_gates = _two_qubit_gate_count(operations)
    original_2q = circuit.two_qubit_gate_count

    return {
        "task_id": qiskit_task_id(graph, circuit),
        "graph_id": graph_id(graph),
        "topology": graph.graph.get("topology", "unknown"),
        "variant": graph.graph.get("variant", "unknown"),
        "graph_seed": graph.graph.get("seed"),
        "circuit_id": circuit.circuit_id,
        "circuit_type": circuit.circuit_type,
        "circuit_seed": circuit.seed,
        "layers": circuit.depth_layers,
        "qiskit_depth": qiskit_depth,
        "qiskit_2q_gates": qiskit_2q_gates,
        "qiskit_swap_count": int(operations.get("swap", 0)),
        "qiskit_r_depth": qiskit_depth / circuit.depth_layers if circuit.depth_layers else None,
        "qiskit_r_2q": qiskit_2q_gates / original_2q if original_2q else None,
        "seed_transpiler": seed_transpiler,
        "optimization_level": optimization_level,
        "qpy_file": str(qpy_path),
        "elapsed_seconds": round(elapsed, 6),
    }


def run_full_qiskit_mapping(
    graphs: Iterable[nx.Graph],
    circuits: Iterable[InteractionCircuit],
    metrics_path: str | Path,
    qpy_dir: str | Path,
    seed_transpiler: int = config.DEFAULT_SEED,
    optimization_level: int = 0,
    max_cases: int | None = None,
) -> dict[str, int]:
    metrics = Path(metrics_path)
    qpy_output = Path(qpy_dir)
    graph_list = list(graphs)
    circuit_list = list(circuits)
    existing = _existing_task_ids(metrics)
    total_cases = len(graph_list) * len(circuit_list)
    completed = 0
    skipped = 0

    for graph in graph_list:
        for circuit in circuit_list:
            task_id = qiskit_task_id(graph, circuit)
            if task_id in existing:
                skipped += 1
                continue
            if max_cases is not None and completed >= max_cases:
                return {
                    "total_cases": total_cases,
                    "completed_this_run": completed,
                    "skipped_existing": skipped,
                }
            row = transpile_case_row(
                graph,
                circuit,
                qpy_output,
                seed_transpiler=seed_transpiler,
                optimization_level=optimization_level,
            )
            _append_row(metrics, row)
            existing.add(task_id)
            completed += 1

    return {
        "total_cases": total_cases,
        "completed_this_run": completed,
        "skipped_existing": skipped,
    }


def run_default_full_qiskit_mapping(project_root: str | Path = ".", max_cases: int | None = None) -> dict[str, int]:
    root = Path(project_root)
    return run_full_qiskit_mapping(
        graphs=build_graph_ensemble(),
        circuits=build_circuit_suite(),
        metrics_path=root / "results" / "metrics" / "qiskit_mapping_full.csv",
        qpy_dir=root / "data" / "circuits" / "compiled_qiskit_full",
        max_cases=max_cases,
    )


if __name__ == "__main__":
    result = run_default_full_qiskit_mapping()
    print(result)