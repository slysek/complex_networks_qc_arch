# Quantum Processor Topologies as Complex Networks

This project investigates how the distribution of the same number of couplings between qubits affects network metrics and the mapping cost of quantum circuits.

## Key Findings & Results

Based on the analysis of 36 physical qubits, 72 couplings, and 12,672 full Qiskit transpilations, we compared 5 hardware topologies:
- **Ring ($k=4$)**: Regular and local.
- **Torus 2D**: 2D geometry.
- **Erdős-Rényi**: Random baseline.
- **Watts-Strogatz ($p=0.1$)**: Compromise between locality and shortcuts.
- **Barabási-Albert**: Contains hubs.

### Network Metrics Summary
| Topology | Avg. Path Length | Diameter | Clustering | Mapping Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| Barabási-Albert | 2.41 | 4.28 | 0.31 | Hubs shorten many long-range interactions |
| Erdős-Rényi | 2.66 | 5.46 | 0.10 | Good random baseline |
| Torus 2D | 3.09 | 6.00 | 0.00 | Natural for local 2D circuits |
| Watts-Strogatz $p=0.1$ | 3.35 | 6.84 | 0.38 | Balance of locality and shortcuts |
| Ring $k=4$ | 4.89 | 9.00 | 0.50 | Regular, but costly for distant pairs |

### Main Transpilation Results
Mapping cost is evaluated mainly by the number of additionally inserted SWAP gates and circuit depth for various interaction patterns (`local_2d`, `random`, `hub_spoke`, `modular`):

| Circuit Type | Best Topology | Avg. SWAPs | Avg. Depth |
| :--- | :--- | :--- | :--- |
| `local_2d` | **Torus 2D** | 0.00 | 23.33 |
| `hub_spoke` | **Barabási-Albert** | 14.95 | 32.19 |
| `modular` | **Barabási-Albert** | 263.00 | 229.69 |
| `random` | **Barabási-Albert** | 407.33 | 321.77 |

**Conclusion:** There is no single best topology. The optimal architecture of a quantum processor depends on the circuits to be executed. Torus 2D is perfectly suited for local 2D circuits, whereas Barabási-Albert is much more beneficial for circuits with global or modular interactions.

## Constant Assumptions

- `N = 36` nodes (physical qubits).
- `E = 72` edges (direct two-qubit couplings).
- Average degree for each main topology: `<k> = 4`.
- Disconnected graphs are excluded from the main results.
- For random models, results are calculated across multiple seeds, not a single realization.

## Project Structure

- `src/` - Project source code.
- `tests/` - Automated tests.
- `data/graphs/` - Saved graph topologies.
- `data/circuits/` - Generated test circuits.
- `results/metrics/` - Validation, metrics, and cost tables.
- `results/plots/` - Comparative plots.
- `notebooks/` - Exploratory data analysis.
- `report/` - Final report.
- `docs/superpowers/` - Specifications and work plans.

## Environment Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Verification

```powershell
python -m pytest
```

## Stage 1 Technical Decisions

- Graph format: GraphML.
- Result tables format: CSV.
- Artifact naming: `{topology}_{variant}_seed{seed}_{artifact}.{ext}`.
- Default seed: `42`.
- Seeds for random realizations: `0..49`.
- Quantum framework for subsequent stages: Qiskit.

## Full Project Pipeline

```powershell
python -m src.pipeline
```

The pipeline generates the full set of graphs, validation and metrics tables, interaction circuits, estimated mapping costs, robustness curves, correlations, scatter plots, charts in `results/plots/`, a representative Qiskit transpilation sample in `results/metrics/qiskit_mapping_sample.csv`, QPY circuits in `data/circuits/compiled_qiskit/`, and the final report `report/final_report.md`.

*Note: The mapping cost is initially calculated using a deterministic shortest-paths/SWAP estimator. Full Qiskit transpilation is noted as a constraint in the report, as it would be too computationally expensive for the entire set of realizations.*
