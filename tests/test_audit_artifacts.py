import json
from pathlib import Path

from src.pipeline import run_pipeline


def test_pipeline_writes_mapping_settings_and_completion_audit(tmp_path):
    run_pipeline(
        project_root=tmp_path,
        graph_seeds=range(1),
        circuit_seeds=range(1),
        layers_options=(2,),
        ws_probabilities=(0.1,),
        write_plots=False,
        write_qiskit_sample=False,
    )

    settings_path = Path(tmp_path) / "results/metrics/mapping_settings.json"
    audit_path = Path(tmp_path) / "report/completion_audit.md"

    assert settings_path.exists()
    assert audit_path.exists()

    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    assert settings["main_mapping_method"] == "shortest_path_swap_estimator"
    assert settings["qiskit_sample"]["basis_gates"] == ["cx", "swap", "h", "x", "rz", "sx"]
    assert settings["qiskit_sample"]["seed_transpiler"] == 42
    assert settings["qiskit_full"]["metrics_file"] == "results/metrics/qiskit_mapping_full.csv"

    audit_text = audit_path.read_text(encoding="utf-8")
    assert "Full project completion audit" in audit_text
    assert "python -m src.qiskit_full_mapping" in audit_text
    assert "qiskit_mapping_full.csv" in audit_text
    assert "validation.csv" in audit_text