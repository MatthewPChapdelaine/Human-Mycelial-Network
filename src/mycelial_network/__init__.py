"""Abstract models for consent-gated network graph simulations."""

from .consensus import ProposalResult, resolve_proposal
from .interchange import (
    InterchangeError,
    load_edge_list,
    load_graphml,
    write_edge_list,
    write_graphml,
)
from .models import Edge, NetworkNode, NodeRole, Signal, SignalDelivery
from .scenario import ScenarioError, load_scenario, run_scenario, validate_scenario
from .simulation import NetworkSimulation

__all__ = [
    "Edge",
    "InterchangeError",
    "NetworkNode",
    "NodeRole",
    "NetworkSimulation",
    "ProposalResult",
    "ScenarioError",
    "Signal",
    "SignalDelivery",
    "load_edge_list",
    "load_graphml",
    "load_scenario",
    "resolve_proposal",
    "run_scenario",
    "validate_scenario",
    "write_edge_list",
    "write_graphml",
]
