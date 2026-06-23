"""Project-wide constants for reproducible topology experiments."""

N_QUBITS = 36
N_EDGES = 72
MEAN_DEGREE = 2 * N_EDGES / N_QUBITS

DEFAULT_SEED = 42
RANDOM_SEEDS = tuple(range(50))

GRAPH_FORMAT = "graphml"
RESULTS_FORMAT = "csv"
FILE_NAMING_PATTERN = "{topology}_{variant}_seed{seed}_{artifact}.{ext}"

WS_REWIRING_PROBABILITIES = (0.01, 0.05, 0.10, 0.30, 1.00)
