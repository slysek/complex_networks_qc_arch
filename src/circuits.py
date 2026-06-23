"""Synthetic two-qubit interaction workloads."""

from __future__ import annotations

from dataclasses import dataclass
import random

from src import project_config as config


Pair = tuple[int, int]
Layer = tuple[Pair, ...]


@dataclass(frozen=True)
class InteractionCircuit:
    circuit_id: str
    circuit_type: str
    depth_layers: int
    seed: int
    layers: tuple[Layer, ...]

    @property
    def two_qubit_gate_count(self) -> int:
        return sum(len(layer) for layer in self.layers)


def _module_index(node: int, module_size: int = 9) -> int:
    return node // module_size


def _make_circuit(
    circuit_type: str,
    layers: int,
    seed: int,
    pairs_by_layer: list[list[Pair]],
) -> InteractionCircuit:
    return InteractionCircuit(
        circuit_id=f"{circuit_type}_layers{layers}_seed{seed}",
        circuit_type=circuit_type,
        depth_layers=layers,
        seed=seed,
        layers=tuple(tuple(layer) for layer in pairs_by_layer),
    )


def generate_random_circuit(
    layers: int,
    seed: int,
    pairs_per_layer: int = 18,
) -> InteractionCircuit:
    rng = random.Random(seed)
    pairs_by_layer: list[list[Pair]] = []
    for _ in range(layers):
        nodes = list(range(config.N_QUBITS))
        rng.shuffle(nodes)
        layer = [tuple(sorted((nodes[2 * i], nodes[2 * i + 1]))) for i in range(pairs_per_layer)]
        pairs_by_layer.append(layer)
    return _make_circuit("random", layers, seed, pairs_by_layer)


def generate_local_2d_circuit(layers: int, seed: int) -> InteractionCircuit:
    patterns: list[list[Pair]] = []
    width = height = 6

    horizontal_even = []
    horizontal_odd = []
    vertical_even = []
    vertical_odd = []
    for x in range(width):
        for y in range(0, height, 2):
            horizontal_even.append((x * height + y, x * height + ((y + 1) % height)))
        for y in range(1, height, 2):
            horizontal_odd.append((x * height + y, x * height + ((y + 1) % height)))
    for x in range(0, width, 2):
        for y in range(height):
            vertical_even.append((x * height + y, ((x + 1) % width) * height + y))
    for x in range(1, width, 2):
        for y in range(height):
            vertical_odd.append((x * height + y, ((x + 1) % width) * height + y))

    patterns.extend([horizontal_even, vertical_even, horizontal_odd, vertical_odd])
    pairs_by_layer = [patterns[index % len(patterns)] for index in range(layers)]
    return _make_circuit("local_2d", layers, seed, pairs_by_layer)


def generate_hub_spoke_circuit(
    layers: int,
    seed: int,
    center: int = 0,
) -> InteractionCircuit:
    others = [node for node in range(config.N_QUBITS) if node != center]
    pairs_by_layer = [[(center, others[index % len(others)])] for index in range(layers)]
    return _make_circuit("hub_spoke", layers, seed, pairs_by_layer)


def generate_modular_circuit(
    layers: int,
    seed: int,
    pairs_per_layer: int = 12,
    within_ratio: float = 0.75,
) -> InteractionCircuit:
    rng = random.Random(seed)
    modules = [list(range(start, start + 9)) for start in range(0, config.N_QUBITS, 9)]
    within_count = int(round(pairs_per_layer * within_ratio))
    pairs_by_layer: list[list[Pair]] = []

    for _ in range(layers):
        layer: list[Pair] = []
        for _ in range(within_count):
            module = rng.choice(modules)
            u, v = rng.sample(module, 2)
            layer.append(tuple(sorted((u, v))))
        for _ in range(pairs_per_layer - within_count):
            first, second = rng.sample(modules, 2)
            layer.append((rng.choice(first), rng.choice(second)))
        pairs_by_layer.append(layer)

    return _make_circuit("modular", layers, seed, pairs_by_layer)


def build_circuit_suite(
    seeds=range(3),
    layers_options=(10, 20, 40),
) -> list[InteractionCircuit]:
    circuits: list[InteractionCircuit] = []
    for seed in seeds:
        for layers in layers_options:
            circuits.append(generate_random_circuit(layers=layers, seed=seed))
            circuits.append(generate_local_2d_circuit(layers=layers, seed=seed))
            circuits.append(generate_hub_spoke_circuit(layers=layers, seed=seed))
            circuits.append(generate_modular_circuit(layers=layers, seed=seed))
    return circuits


def flatten_interaction_rows(circuit: InteractionCircuit) -> list[dict[str, object]]:
    rows = []
    for layer_index, layer in enumerate(circuit.layers):
        for pair_index, (u, v) in enumerate(layer):
            rows.append(
                {
                    "circuit_id": circuit.circuit_id,
                    "circuit_type": circuit.circuit_type,
                    "depth_layers": circuit.depth_layers,
                    "seed": circuit.seed,
                    "layer_index": layer_index,
                    "pair_index": pair_index,
                    "qubit_u": int(u),
                    "qubit_v": int(v),
                    "same_module": _module_index(u) == _module_index(v),
                }
            )
    return rows
