from src import project_config as config


def test_global_graph_contract_matches_project_assumptions():
    assert config.N_QUBITS == 36
    assert config.N_EDGES == 72
    assert config.MEAN_DEGREE == 4.0


def test_reproducibility_and_format_defaults_are_explicit():
    assert config.DEFAULT_SEED == 42
    assert config.RANDOM_SEEDS == tuple(range(50))
    assert config.GRAPH_FORMAT == "graphml"
    assert config.RESULTS_FORMAT == "csv"
    assert config.FILE_NAMING_PATTERN == "{topology}_{variant}_seed{seed}_{artifact}.{ext}"


def test_watts_strogatz_probabilities_follow_project_plan():
    assert config.WS_REWIRING_PROBABILITIES == (0.01, 0.05, 0.10, 0.30, 1.00)
