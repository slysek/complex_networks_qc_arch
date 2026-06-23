import csv

from src.circuits import InteractionCircuit
from src.qiskit_full_mapping import run_full_qiskit_mapping
from src.topologies import generate_torus_2d


def test_run_full_qiskit_mapping_writes_resumable_csv_and_qpy(tmp_path):
    graph = generate_torus_2d()
    circuit = InteractionCircuit(
        circuit_id="tiny_layers1_seed0",
        circuit_type="tiny",
        depth_layers=1,
        seed=0,
        layers=(((0, 1),),),
    )

    result = run_full_qiskit_mapping(
        graphs=[graph],
        circuits=[circuit],
        metrics_path=tmp_path / "qiskit_full.csv",
        qpy_dir=tmp_path / "qpy",
    )

    assert result["total_cases"] == 1
    assert result["completed_this_run"] == 1
    assert result["skipped_existing"] == 0
    assert (tmp_path / "qiskit_full.csv").exists()
    assert len(list((tmp_path / "qpy").glob("*.qpy"))) == 1

    with (tmp_path / "qiskit_full.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["task_id"] == "torus_2d_6x6__tiny_layers1_seed0"
    assert int(rows[0]["qiskit_2q_gates"]) >= 1

    resumed = run_full_qiskit_mapping(
        graphs=[graph],
        circuits=[circuit],
        metrics_path=tmp_path / "qiskit_full.csv",
        qpy_dir=tmp_path / "qpy",
    )
    assert resumed["completed_this_run"] == 0
    assert resumed["skipped_existing"] == 1