# Quantum Processor Topologies as Complex Networks

**Same 36 qubits. Same 72 links. Which wiring runs quantum circuits at the lowest cost?**

![Five networks with 36 nodes and 72 links each: ring, 2D torus, Watts-Strogatz, Erdős-Rényi and Barabási-Albert. The Barabási-Albert network has a few large hubs.](assets/topologies.png)

<sub>One sample of each topology. A larger dot has more links. On the torus, the open lines connect to the opposite side.</sub>

A two-qubit gate needs two qubits with a direct link. If there is no link, the compiler adds **SWAP** gates to bring the two states together. Thus the wiring of the processor has an effect on the cost of the circuit. This project measures that cost with Qiskit.

## Result

![Mean SWAP count and mean circuit depth for five topologies and four circuit types. Barabási-Albert adds the fewest SWAPs for hub_spoke, modular and random circuits. Torus 2D has the lowest depth for local_2d, modular and random circuits.](assets/mapping_cost.png)

<sub>Mean values. Blue is the lowest cost in each panel. Each panel has its own scale.</sub>

- **No topology is the best for all circuits.** The answer depends on the circuit type and on the cost that you measure.
- **Hubs decrease the SWAP count.** Barabási-Albert adds the fewest SWAPs for three of the four circuit types.
- **Hubs also become a bottleneck.** Many routes go through the same few qubits, and a qubit can do only one gate at a time. Barabási-Albert has the largest depth for `local_2d`, `modular` and `random`.
- **Torus 2D has the lowest depth** for the same three circuit types. It adds no SWAPs for `local_2d`, because those circuits use only torus links.

<details>
<summary>Exact values (SWAPs / depth)</summary>

| Topology | `local_2d` | `hub_spoke` | `modular` | `random` |
| :--- | ---: | ---: | ---: | ---: |
| Ring | 627.00 / 153.33 | 17.00 / 37.33 | 641.89 / 188.44 | 995.00 / 205.89 |
| Torus 2D | **0.00** / **23.33** | 29.67 / 44.33 | 359.89 / **146.56** | 507.11 / **165.89** |
| Watts-Strogatz (p = 0.1) | 570.29 / 221.71 | 17.47 / 38.09 | 412.71 / 176.16 | 673.20 / 243.27 |
| Erdős-Rényi | 491.45 / 235.80 | 31.94 / 41.78 | 334.64 / 177.98 | 499.80 / 234.04 |
| Barabási-Albert | 404.71 / 323.71 | **14.95** / **32.19** | **262.83** / 229.48 | **407.19** / 321.12 |

These values are from Qiskit 2.6.3. A different version can give slightly different values.

</details>

## Method

```mermaid
flowchart LR
    A["5 topologies<br/>352 graphs"] --> C["Qiskit<br/>transpiler"]
    B["4 circuit types<br/>36 circuits"] --> C
    C --> D["12,672<br/>compiled circuits"]
    D --> E["SWAP count<br/>and depth"]
```

- All graphs are connected and have 36 nodes, 72 edges and a mean degree of 4.
- Each random model has 50 graphs (seeds `0..49`). Watts-Strogatz has 50 graphs for each of five `p` values. The figures and tables on this page use `p = 0.1`.
- Each circuit type has 3 seeds and 3 lengths (10, 20 and 40 layers).

**Limits of the result**

- The transpiler runs at `optimization_level=0`. Circuit qubit `i` always starts on node `i`. A higher level selects a better start position and may change the ranking.
- This start position helps Barabási-Albert with `hub_spoke`. The center of the circuit is qubit 0, and node 0 is usually one of the hubs.

## Network metrics

| Topology | Mean path length | Diameter | Clustering | Largest degree |
| :--- | ---: | ---: | ---: | ---: |
| Barabási-Albert | 2.41 | 4.28 | 0.31 | 15.46 |
| Erdős-Rényi | 2.66 | 5.46 | 0.10 | 8.34 |
| Torus 2D | 3.09 | 6.00 | 0.00 | 4.00 |
| Watts-Strogatz (p = 0.1) | 3.35 | 6.84 | 0.38 | 5.56 |
| Ring | 4.89 | 9.00 | 0.50 | 4.00 |

## Run the project

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python -m pytest                   # Tests
python -m src.qiskit_full_mapping  # 12,672 transpilations. You can stop and continue this step.
python -m src.pipeline             # Graphs, metrics, plots and the report
python -m src.readme_figures       # The two figures on this page
```

`src.pipeline` also calculates a fast cost estimate from shortest paths, robustness curves and correlations. Run `src.qiskit_full_mapping` first, because the report includes its results.

## Project structure

| Path | Contents |
| :--- | :--- |
| `src/` | Source code |
| `tests/` | Automated tests |
| `assets/` | Figures for this page |
| `data/graphs/` | Generated graphs (GraphML) |
| `data/circuits/` | Generated circuits (CSV and QPY) |
| `results/metrics/` | Metrics and cost tables (CSV) |
| `results/plots/` | Plots from the pipeline |
| `report/` | Final report (in Polish) |

Git does not track the generated files in `data/`, `results/` and `report/`. Graph files use the name format `{topology}_{variant}_seed{seed}_graph.graphml`. The ring and the torus have no seed.
