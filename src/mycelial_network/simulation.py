"""Deterministic-by-seed network growth and signal propagation."""

from __future__ import annotations

import random
from collections import deque
from math import isfinite

from .models import Edge, NetworkNode, Signal, SignalDelivery


class NetworkSimulation:
    """A small in-memory graph simulator; it performs no real-world I/O."""

    def __init__(self, *, seed: int = 0) -> None:
        self.nodes: dict[str, NetworkNode] = {}
        self.edges: dict[frozenset[str], Edge] = {}
        self._random = random.Random(seed)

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
    ) -> Edge:
        first, second = self._get_pair(first_id, second_id)
        if first_id == second_id:
            raise ValueError("an edge must connect two different nodes")
        edge = Edge(first_id, second_id, max_distance, consent_required)
        key = frozenset((first_id, second_id))
        if key in self.edges:
            raise ValueError(f"edge {first_id!r}--{second_id!r} already exists")
        self.edges[key] = edge
        return edge

    def grow(
        self,
        *,
        radius: float,
        resource_cost: float = 0.1,
        max_new_edges: int | None = None,
    ) -> list[Edge]:
        """Connect nearby opted-in nodes, spending a fixed resource cost per end."""
        if (
            not isfinite(radius)
            or not isfinite(resource_cost)
            or radius < 0
            or resource_cost < 0
        ):
            raise ValueError("radius and resource_cost must be finite and non-negative")
        if max_new_edges is not None and max_new_edges < 0:
            raise ValueError("max_new_edges must be non-negative")

        candidates: list[tuple[str, str]] = []
        node_ids = sorted(self.nodes)
        for index, first_id in enumerate(node_ids):
            first = self.nodes[first_id]
            if not first.opted_in:
                continue
            for second_id in node_ids[index + 1 :]:
                second = self.nodes[second_id]
                key = frozenset((first_id, second_id))
                if (
                    second.opted_in
                    and key not in self.edges
                    and first.distance_to(second) <= radius
                    and first.resource >= resource_cost
                    and second.resource >= resource_cost
                ):
                    candidates.append((first_id, second_id))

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
    ) -> list[SignalDelivery]:
        """Deliver a signal over active edges with per-hop attenuation."""
        if not isfinite(decay) or not 0 <= decay <= 1:
            raise ValueError("decay must be between 0 and 1")
        if not isfinite(min_strength) or not 0 <= min_strength <= 1:
            raise ValueError("min_strength must be between 0 and 1")
        if max_hops < 0:
            raise ValueError("max_hops must be non-negative")
        if signal.origin not in self.nodes:
            raise ValueError(f"unknown signal origin {signal.origin!r}")

        deliveries = [
            SignalDelivery(signal.signal_id, signal.origin, 0, signal.initial_strength)
        ]
        best_strength = {signal.origin: signal.initial_strength}
        frontier = deque([(signal.origin, signal.initial_strength, 0)])
        adjacency: dict[str, list[str]] = {node_id: [] for node_id in self.nodes}
        for edge in self.active_edges():
            adjacency[edge.source].append(edge.target)
            adjacency[edge.target].append(edge.source)

        while frontier:
            node_id, strength, hops = frontier.popleft()
            if hops >= max_hops:
                continue
            for neighbor_id in adjacency[node_id]:
                next_strength = strength * (1 - decay)
                if next_strength < min_strength:
                    continue
                if next_strength <= best_strength.get(neighbor_id, -1):
                    continue
                best_strength[neighbor_id] = next_strength
                delivery = SignalDelivery(
                    signal.signal_id, neighbor_id, hops + 1, next_strength
                )
                deliveries.append(delivery)
                frontier.append((neighbor_id, next_strength, hops + 1))

        return deliveries

    def active_edges(self) -> list[Edge]:
        return [
            edge
            for edge in self.edges.values()
            if edge.is_active(self.nodes[edge.source], self.nodes[edge.target])
        ]

    def _get_pair(self, first_id: str, second_id: str) -> tuple[NetworkNode, NetworkNode]:
        try:
            return self.nodes[first_id], self.nodes[second_id]
        except KeyError as error:
            raise ValueError(f"unknown node {error.args[0]!r}") from error
