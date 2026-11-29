"""Small domain objects used by the network simulation."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Literal

NodeRole = Literal["generic", "tree_relay", "human_endpoint"]
NODE_ROLES: tuple[NodeRole, ...] = ("generic", "tree_relay", "human_endpoint")
_NODE_ROLE_SET = frozenset(NODE_ROLES)


def _is_finite_number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


@dataclass
class NetworkNode:
    """A simulated participant or service with explicit opt-in and resources."""

    node_id: str
    x: float
    y: float
    resource: float = 1.0
    opted_in: bool = False
    resource_capacity: float = 1.0
    regeneration_rate: float = 0.1
    role: NodeRole = "generic"

    def __post_init__(self) -> None:
        if not self.node_id:
            raise ValueError("node_id must not be empty")
        if not all(_is_finite_number(value) for value in (
            self.x, self.y, self.resource, self.resource_capacity,
            self.regeneration_rate,
        )):
            raise ValueError("coordinates and resource values must be finite numbers")
        if self.resource < 0:
            raise ValueError("resource must be non-negative")
        if self.resource_capacity < self.resource:
            raise ValueError("resource_capacity must be at least resource")
        if self.regeneration_rate < 0:
            raise ValueError("regeneration_rate must be non-negative")
        if not isinstance(self.opted_in, bool):
            raise ValueError("opted_in must be a boolean")
        if not isinstance(self.role, str) or self.role not in _NODE_ROLE_SET:
            raise ValueError(
                f"role must be one of {', '.join(NODE_ROLES)}"
            )

    def distance_to(self, other: NetworkNode) -> float:
        return hypot(self.x - other.x, self.y - other.y)


@dataclass
class Edge:
    """A link with simulated consent, reliability, loss, and repair state."""

    source: str
    target: str
    max_distance: float
    consent_required: bool = True
    reliability: float = 1.0
    loss: float = 0.0
    latency: int = 1
    broken: bool = False

    def __post_init__(self) -> None:
        if self.source == self.target:
            raise ValueError("an edge must connect two different nodes")
        if (
            isinstance(self.max_distance, bool)
            or not _is_finite_number(self.max_distance)
            or self.max_distance < 0
        ):
            raise ValueError("max_distance must be finite and non-negative")
        if (
            isinstance(self.reliability, bool)
            or not _is_finite_number(self.reliability)
            or not 0 <= self.reliability <= 1
        ):
            raise ValueError("reliability must be between 0 and 1")
        if (
            isinstance(self.loss, bool)
            or not _is_finite_number(self.loss)
            or not 0 <= self.loss <= 1
        ):
            raise ValueError("loss must be between 0 and 1")
        if isinstance(self.latency, bool) or not isinstance(self.latency, int):
            raise ValueError("latency must be a positive integer")
        if self.latency < 1:
            raise ValueError("latency must be a positive integer")
        if not isinstance(self.consent_required, bool) or not isinstance(
            self.broken, bool
        ):
            raise ValueError("consent_required and broken must be booleans")

    def other(self, node_id: str) -> str:
        if node_id == self.source:
            return self.target
        if node_id == self.target:
            return self.source
        raise ValueError(f"{node_id!r} is not an endpoint of this edge")

    def is_active(self, first: NetworkNode, second: NetworkNode) -> bool:
        return not self.broken and self.is_active_without_damage(first, second)

    def is_active_without_damage(
        self, first: NetworkNode, second: NetworkNode
    ) -> bool:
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
        if not _is_finite_number(self.initial_strength) or not (
            0 <= self.initial_strength <= 1
        ):
            raise ValueError("initial_strength must be between 0 and 1")


@dataclass(frozen=True)
class SignalDelivery:
    signal_id: str
    node_id: str
    hops: int
    strength: float
    tick: int
