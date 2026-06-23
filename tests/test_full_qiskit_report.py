from pathlib import Path

import pandas as pd

from src.pipeline import run_pipeline


def test_pipeline_report_includes_existing_full_qiskit_results(tmp_path):
    metrics_dir = Path(tmp_path) / "results" / "metrics"
    metrics_dir.mkdir(parents=True)
    pd.DataFrame(
        [
            {
                "task_id": "g__c",
                "graph_id": "g",
                "topology": "toy",
                "variant": "v",
                "graph_seed": 0,
                "circuit_id": "c",
                "circuit_type": "random",
                "circuit_seed": 0,
                "layers": 1,
                "qiskit_depth": 2,
                "qiskit_2q_gates": 3,
                "qiskit_swap_count": 1,
                "qiskit_r_depth": 2.0,
                "qiskit_r_2q": 3.0,
                "seed_transpiler": 42,
                "optimization_level": 0,
                "qpy_file": "toy.qpy",
                "elapsed_seconds": 0.1,
            }
        ]
    ).to_csv(metrics_dir / "qiskit_mapping_full.csv", index=False)

    run_pipeline(
        project_root=tmp_path,
        graph_seeds=range(1),
        circuit_seeds=range(1),
        layers_options=(2,),
        ws_probabilities=(0.1,),
        write_plots=False,
        write_qiskit_sample=False,
    )

    report = (Path(tmp_path) / "report" / "final_report.md").read_text(encoding="utf-8")
    audit = (Path(tmp_path) / "report" / "completion_audit.md").read_text(encoding="utf-8")

    assert "Pelna transpilacja Qiskit" in report
    assert "qiskit_mapping_full.csv" in audit
    assert "rows=1" in audit