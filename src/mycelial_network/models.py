"""Small domain objects used by the network simulation."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite


@dataclass
class NetworkNode:
    """A simulated participant or service with an explicit opt-in flag."""

    node_id: str
    x: float
    y: float
    resource: float = 1.0
    opted_in: bool = True

    def __post_init__(self) -> None:
        if not self.node_id:
            raise ValueError("node_id must not be empty")
        if not all(isfinite(value) for value in (self.x, self.y, self.resource)):
            raise ValueError("coordinates and resource must be finite")
        if self.resource < 0:
            raise ValueError("resource must be non-negative")

    def distance_to(self, other: NetworkNode) -> float:
        return hypot(self.x - other.x, self.y - other.y)


@dataclass(frozen=True)
class Edge:
    """A link that is usable only while both endpoints consent and are in range."""

    source: str
    target: str
    max_distance: float
    consent_required: bool = True

    def __post_init__(self) -> None:
        if self.source == self.target:
            raise ValueError("an edge must connect two different nodes")
        if not isfinite(self.max_distance) or self.max_distance < 0:
            raise ValueError("max_distance must be finite and non-negative")

    def other(self, node_id: str) -> str:
        if node_id == self.source:
            return self.target
        if node_id == self.target:
            return self.source
        raise ValueError(f"{node_id!r} is not an endpoint of this edge")

    def is_active(self, first: NetworkNode, second: NetworkNode) -> bool:
        consent_ok = (
            not self.consent_required or (first.opted_in and second.opted_in)
        )
        return consent_ok and first.distance_to(second) <= self.max_distance


@dataclass(frozen=True)
class Signal:
    """A message for simulation; payloads are intentionally not interpreted."""

    signal_id: str
    origin: str
    payload: str
    initial_strength: float = 1.0

    def __post_init__(self) -> None:
        if not self.signal_id or not self.origin:
            raise ValueError("signal_id and origin must not be empty")
        if not 0 <= self.initial_strength <= 1:
            raise ValueError("initial_strength must be between 0 and 1")


@dataclass(frozen=True)
class SignalDelivery:
    signal_id: str
    node_id: str
    hops: int
    strength: float
