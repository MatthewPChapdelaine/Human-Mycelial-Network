"""Tick-based, deterministic-by-seed network simulation."""

from __future__ import annotations

import heapq
import random
from collections import defaultdict
from math import floor, isfinite

from .models import Edge, NetworkNode, Signal, SignalDelivery


class NetworkSimulation:
    """An in-memory graph simulator; it performs no real-world I/O."""

    def __init__(self, *, seed: int = 0) -> None:
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise ValueError("seed must be an integer")
        self.nodes: dict[str, NetworkNode] = {}
        self.edges: dict[frozenset[str], Edge] = {}
        self._random = random.Random(seed)
        self.tick_count = 0

    def add_node(self, node: NetworkNode) -> None:
        if node.node_id in self.nodes:
            raise ValueError(f"node {node.node_id!r} already exists")
        self.nodes[node.node_id] = node

    def connect(
        self,
        first_id: str,
        second_id: str,
        *,
        max_distance: float,
        consent_required: bool = True,
        reliability: float = 1.0,
        loss: float = 0.0,
        latency: int = 1,
    ) -> Edge:
        first, second = self._get_pair(first_id, second_id)
        if first_id == second_id:
            raise ValueError("an edge must connect two different nodes")
        edge = Edge(
            first_id, second_id, max_distance, consent_required,
            reliability, loss, latency,
        )
        key = frozenset((first_id, second_id))
        if key in self.edges:
            raise ValueError(f"edge {first_id!r}--{second_id!r} already exists")
        self.edges[key] = edge
        return edge

    def remove_edge(self, first_id: str, second_id: str) -> Edge:
        """Permanently remove a link from the graph."""
        self._get_pair(first_id, second_id)
        key = frozenset((first_id, second_id))
        try:
            return self.edges.pop(key)
        except KeyError as error:
            raise ValueError(
                f"edge {first_id!r}--{second_id!r} does not exist"
            ) from error

    def break_edge(self, first_id: str, second_id: str) -> Edge:
        """Mark a link broken so a later tick may repair it."""
        self._get_pair(first_id, second_id)
        key = frozenset((first_id, second_id))
        try:
            edge = self.edges[key]
        except KeyError as error:
            raise ValueError(
                f"edge {first_id!r}--{second_id!r} does not exist"
            ) from error
        edge.broken = True
        return edge

    def advance_tick(self, *, repair_cost: float = 0.1) -> list[Edge]:
        """Regenerate node resources and repair feasible broken links."""
        if (
            isinstance(repair_cost, bool)
            or not isfinite(repair_cost)
            or repair_cost < 0
        ):
            raise ValueError("repair_cost must be finite and non-negative")
        self.tick_count += 1
        for node in self.nodes.values():
            node.resource = min(
                node.resource_capacity,
                node.resource + node.regeneration_rate,
            )

        repaired: list[Edge] = []
        broken_edges = sorted(
            (edge for edge in self.edges.values() if edge.broken),
            key=lambda edge: (edge.source, edge.target),
        )
        for edge in broken_edges:
            first, second = self._get_pair(edge.source, edge.target)
            if not edge.is_active_without_damage(first, second):
                continue
            if first.resource < repair_cost or second.resource < repair_cost:
                continue
            first.resource -= repair_cost
            second.resource -= repair_cost
            edge.broken = False
            repaired.append(edge)
        return repaired

    def grow(
        self,
        *,
        radius: float,
        resource_cost: float = 0.1,
        max_new_edges: int | None = None,
        reliability: float = 1.0,
        loss: float = 0.0,
        latency: int = 1,
    ) -> list[Edge]:
        """Connect nearby opted-in nodes using a spatial index."""
        if (
            isinstance(radius, bool)
            or isinstance(resource_cost, bool)
            or not isfinite(radius)
            or not isfinite(resource_cost)
            or radius < 0
            or resource_cost < 0
        ):
            raise ValueError("radius and resource_cost must be finite and non-negative")
        if max_new_edges is not None and (
            isinstance(max_new_edges, bool) or max_new_edges < 0
        ):
            raise ValueError("max_new_edges must be non-negative")
        # Validate link parameters even if this call finds no candidates.
        Edge("_first", "_second", max(radius, 0), True, reliability, loss, latency)

        opted_in = [node for node in self.nodes.values() if node.opted_in]
        buckets: dict[tuple[int, int], list[NetworkNode]] = defaultdict(list)
        if radius == 0:
            for node in opted_in:
                buckets[(node.x, node.y)].append(node)
        else:
            for node in opted_in:
                buckets[(floor(node.x / radius), floor(node.y / radius))].append(
                    node
                )

        candidate_pairs: set[tuple[str, str]] = set()
        offsets = ((0, 0), (0, 1), (1, -1), (1, 0), (1, 1))
        for (cell_x, cell_y), bucket in buckets.items():
            for offset_x, offset_y in offsets:
                other_bucket = buckets.get((cell_x + offset_x, cell_y + offset_y), ())
                for first in bucket:
                    for second in other_bucket:
                        if first is second or (
                            offset_x == 0 and offset_y == 0
                            and first.node_id >= second.node_id
                        ):
                            continue
                        if first.distance_to(second) > radius:
                            continue
                        key = frozenset((first.node_id, second.node_id))
                        if key not in self.edges:
                            candidate_pairs.add(tuple(sorted(
                                (first.node_id, second.node_id)
                            )))

        candidates = [
            pair for pair in sorted(candidate_pairs)
            if self.nodes[pair[0]].resource >= resource_cost
            and self.nodes[pair[1]].resource >= resource_cost
        ]

        self._random.shuffle(candidates)
        created: list[Edge] = []
        for first_id, second_id in candidates:
            if max_new_edges is not None and len(created) >= max_new_edges:
                break
            first, second = self._get_pair(first_id, second_id)
            if first.resource < resource_cost or second.resource < resource_cost:
                continue
            first.resource -= resource_cost
            second.resource -= resource_cost
            created.append(
                self.connect(
                    first_id,
                    second_id,
                    max_distance=radius,
                    consent_required=True,
                    reliability=reliability,
                    loss=loss,
                    latency=latency,
                )
            )
        return created

    def propagate(
        self,
        signal: Signal,
        *,
        decay: float = 0.2,
        min_strength: float = 0.05,
        max_hops: int = 10,
        max_ticks: int = 10,
    ) -> list[SignalDelivery]:
        """Route a signal through lossy, probabilistic links over simulated ticks."""
        if isinstance(decay, bool) or not isfinite(decay) or not 0 <= decay <= 1:
            raise ValueError("decay must be between 0 and 1")
        if (
            isinstance(min_strength, bool)
            or not isfinite(min_strength)
            or not 0 <= min_strength <= 1
        ):
            raise ValueError("min_strength must be between 0 and 1")
        if isinstance(max_hops, bool) or max_hops < 0:
            raise ValueError("max_hops must be non-negative")
        if (
            isinstance(max_ticks, bool)
            or not isinstance(max_ticks, int)
            or max_ticks < 0
        ):
            raise ValueError("max_ticks must be a non-negative integer")
        if signal.origin not in self.nodes:
            raise ValueError(f"unknown signal origin {signal.origin!r}")
        if not self.nodes[signal.origin].opted_in:
            return []

        start_tick = self.tick_count
        deliveries = {
            signal.origin: SignalDelivery(
                signal.signal_id, signal.origin, 0,
                signal.initial_strength, start_tick,
            )
        }
        best_state = {
            (signal.origin, start_tick, 0): signal.initial_strength
        }
        frontier = [(start_tick, 0, signal.origin, signal.initial_strength)]
        adjacency: dict[str, list[tuple[str, Edge]]] = {
            node_id: [] for node_id in self.nodes
        }
        for edge in self.active_edges():
            if not (
                self.nodes[edge.source].opted_in
                and self.nodes[edge.target].opted_in
            ):
                continue
            adjacency[edge.source].append((edge.target, edge))
            adjacency[edge.target].append((edge.source, edge))
        for neighbors in adjacency.values():
            neighbors.sort(key=lambda item: (item[0], item[1].latency))

        while frontier:
            tick, hops, node_id, strength = heapq.heappop(frontier)
            state_key = (node_id, tick, hops)
            if best_state.get(state_key) != strength:
                continue
            if hops >= max_hops or (
                hops > 0 and self.nodes[node_id].role == "human_endpoint"
            ):
                continue
            for neighbor_id, edge in adjacency[node_id]:
                arrival_tick = tick + edge.latency
                if arrival_tick - start_tick > max_ticks:
                    continue
                if edge.reliability < 1:
                    if edge.reliability == 0 or (
                        self._random.random() >= edge.reliability
                    ):
                        continue
                next_strength = (
                    strength * (1 - decay) ** edge.latency * (1 - edge.loss)
                )
                if next_strength < min_strength:
                    continue
                next_hops = hops + 1
                next_state = (neighbor_id, arrival_tick, next_hops)
                if next_strength <= best_state.get(next_state, -1):
                    continue
                best_state[next_state] = next_strength
                delivery = SignalDelivery(
                    signal.signal_id, neighbor_id, next_hops, next_strength,
                    arrival_tick,
                )
                current_delivery = deliveries.get(neighbor_id)
                if current_delivery is None or (
                    next_strength > current_delivery.strength
                    or (
                        next_strength == current_delivery.strength
                        and arrival_tick < current_delivery.tick
                    )
                ):
                    deliveries[neighbor_id] = delivery
                heapq.heappush(
                    frontier,
                    (arrival_tick, next_hops, neighbor_id, next_strength),
                )

        return sorted(
            deliveries.values(),
            key=lambda item: (item.tick, item.hops, item.node_id),
        )

    def active_edges(self) -> list[Edge]:
        return [
            edge
            for edge in self.edges.values()
            if edge.is_active(self.nodes[edge.source], self.nodes[edge.target])
        ]

    def _get_pair(
        self, first_id: str, second_id: str
    ) -> tuple[NetworkNode, NetworkNode]:
        try:
            return self.nodes[first_id], self.nodes[second_id]
        except KeyError as error:
            raise ValueError(f"unknown node {error.args[0]!r}") from error
