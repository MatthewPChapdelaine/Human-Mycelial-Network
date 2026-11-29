"""Versioned JSON scenario loading and execution."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from .consensus import resolve_proposal
from .models import NODE_ROLES, NetworkNode, Signal
from .simulation import NetworkSimulation

SCENARIO_VERSION = 5
SUPPORTED_SCENARIO_VERSIONS = (3, 4, SCENARIO_VERSION)
EVIDENCE_STATUSES = (
    "concept",
    "hypothesis",
    "simulated",
    "bench_tested",
    "field_observed",
    "independently_replicated",
)
SOURCE_COMPONENTS = (
    "living_tree",
    "tree_side_front_end",
    "modem_gateway",
    "hand_dock",
    "conventional_network",
    "integrated_path",
)


class ScenarioError(ValueError):
    """Raised when a scenario file is invalid or cannot be executed."""


def load_scenario(path: str | Path) -> dict[str, Any]:
    """Read and validate a scenario JSON document from disk."""
    scenario_path = Path(path)
    try:
        raw = scenario_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ScenarioError(f"cannot read {scenario_path}: {error}") from error
    try:
        document = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ScenarioError(
            f"{scenario_path}:{error.lineno}:{error.colno}: invalid JSON: {error.msg}"
        ) from error
    return validate_scenario(document)


def validate_scenario(document: Any) -> dict[str, Any]:
    """Validate keys, types, references, and supported schema version."""
    root = _object(document, "scenario")
    _keys(root, {"version", "seed", "nodes", "edges", "simulation", "growth",
                 "signals", "propagation", "proposals", "calibration",
                 "observations"},
          {"version", "nodes"}, "scenario")
    version = _integer(root["version"], "version", minimum=1)
    if version not in SUPPORTED_SCENARIO_VERSIONS:
        raise ScenarioError(
            f"unsupported scenario version {version}; supported versions are "
            f"{', '.join(map(str, SUPPORTED_SCENARIO_VERSIONS))}"
        )
    if "calibration" in root and version < 5:
        raise ScenarioError("calibration metadata requires scenario version 5")
    if "observations" in root and version < 5:
        raise ScenarioError("observation metadata requires scenario version 5")

    seed = _integer(root.get("seed", 0), "seed")
    nodes_data = _array(root["nodes"], "nodes")
    nodes: list[dict[str, Any]] = []
    node_ids: set[str] = set()
    for index, value in enumerate(nodes_data):
        context = f"nodes[{index}]"
        item = _object(value, context)
        _keys(item, {"id", "x", "y", "resource", "opted_in",
                     "resource_capacity", "regeneration_rate", "role"},
              {"id", "x", "y"}, context)
        node_id = _string(item["id"], f"{context}.id")
        if node_id in node_ids:
            raise ScenarioError(f"{context}.id duplicates node {node_id!r}")
        node_ids.add(node_id)
        role = _string(item.get("role", "generic"), f"{context}.role")
        if role not in NODE_ROLES:
            raise ScenarioError(
                f"{context}.role must be one of {', '.join(NODE_ROLES)}"
            )
        nodes.append({
            "id": node_id,
            "x": _number(item["x"], f"{context}.x"),
            "y": _number(item["y"], f"{context}.y"),
            "resource": _number(item.get("resource", 1.0), f"{context}.resource",
                                minimum=0),
            "opted_in": _boolean(item.get("opted_in", False),
                                  f"{context}.opted_in"),
            "resource_capacity": _number(
                item.get("resource_capacity", 1.0),
                f"{context}.resource_capacity", minimum=0,
            ),
            "regeneration_rate": _number(
                item.get("regeneration_rate", 0.1),
                f"{context}.regeneration_rate", minimum=0,
            ),
            "role": role,
        })
        if nodes[-1]["resource"] > nodes[-1]["resource_capacity"]:
            raise ScenarioError(
                f"{context}.resource_capacity must be at least resource"
            )

    edges_data = _array(root.get("edges", []), "edges")
    edges: list[dict[str, Any]] = []
    edge_keys: set[frozenset[str]] = set()
    for index, value in enumerate(edges_data):
        context = f"edges[{index}]"
        item = _object(value, context)
        _keys(item, {"source", "target", "max_distance", "consent_required",
                     "reliability", "loss", "latency", "broken"},
              {"source", "target", "max_distance"}, context)
        source = _string(item["source"], f"{context}.source")
        target = _string(item["target"], f"{context}.target")
        if source not in node_ids or target not in node_ids:
            raise ScenarioError(f"{context} references an unknown node")
        if source == target:
            raise ScenarioError(f"{context} must connect different nodes")
        key = frozenset((source, target))
        if key in edge_keys:
            raise ScenarioError(f"{context} duplicates an existing edge")
        edge_keys.add(key)
        edges.append({
            "source": source,
            "target": target,
            "max_distance": _number(item["max_distance"],
                                     f"{context}.max_distance", minimum=0),
            "consent_required": _boolean(item.get("consent_required", True),
                                          f"{context}.consent_required"),
            "reliability": _number(item.get("reliability", 1.0),
                                   f"{context}.reliability",
                                   minimum=0, maximum=1),
            "loss": _number(item.get("loss", 0.0), f"{context}.loss",
                            minimum=0, maximum=1),
            "latency": _integer(item.get("latency", 1),
                                f"{context}.latency", minimum=1),
            "broken": _boolean(item.get("broken", False), f"{context}.broken"),
        })

    simulation_data = _object(root.get("simulation", {}), "simulation")
    _keys(simulation_data, {"ticks", "repair_cost"}, set(), "simulation")
    simulation = {
        "ticks": _integer(simulation_data.get("ticks", 1), "simulation.ticks",
                          minimum=0),
        "repair_cost": _number(simulation_data.get("repair_cost", 0.1),
                               "simulation.repair_cost", minimum=0),
    }

    growth_data = _object(root.get("growth", {}), "growth")
    _keys(growth_data, {"radius", "resource_cost", "max_new_edges",
                        "reliability", "loss", "latency"}, set(), "growth")
    growth = {
        "radius": _number(growth_data.get("radius", 1.0), "growth.radius",
                          minimum=0),
        "resource_cost": _number(growth_data.get("resource_cost", 0.1),
                                 "growth.resource_cost", minimum=0),
        "max_new_edges": growth_data.get("max_new_edges"),
        "reliability": _number(growth_data.get("reliability", 1.0),
                               "growth.reliability", minimum=0, maximum=1),
        "loss": _number(growth_data.get("loss", 0.0), "growth.loss",
                        minimum=0, maximum=1),
        "latency": _integer(growth_data.get("latency", 1),
                            "growth.latency", minimum=1),
    }
    if growth["max_new_edges"] is not None:
        growth["max_new_edges"] = _integer(
            growth["max_new_edges"], "growth.max_new_edges", minimum=0
        )

    propagation_data = _object(root.get("propagation", {}), "propagation")
    _keys(propagation_data, {"decay", "min_strength", "max_hops", "max_ticks"},
          set(), "propagation")
    propagation = {
        "decay": _number(propagation_data.get("decay", 0.2),
                         "propagation.decay", minimum=0, maximum=1),
        "min_strength": _number(propagation_data.get("min_strength", 0.05),
                                "propagation.min_strength", minimum=0,
                                maximum=1),
        "max_hops": _integer(propagation_data.get("max_hops", 10),
                             "propagation.max_hops", minimum=0),
        "max_ticks": _integer(propagation_data.get("max_ticks", 10),
                              "propagation.max_ticks", minimum=0),
    }

    signals_data = _array(root.get("signals", []), "signals")
    signals: list[dict[str, Any]] = []
    signal_ids: set[str] = set()
    for index, value in enumerate(signals_data):
        context = f"signals[{index}]"
        item = _object(value, context)
        _keys(item, {"id", "origin", "payload", "initial_strength"},
              {"id", "origin", "payload"}, context)
        signal_id = _string(item["id"], f"{context}.id")
        if signal_id in signal_ids:
            raise ScenarioError(f"{context}.id duplicates signal {signal_id!r}")
        signal_ids.add(signal_id)
        origin = _string(item["origin"], f"{context}.origin")
        if origin not in node_ids:
            raise ScenarioError(f"{context}.origin references unknown node {origin!r}")
        signals.append({
            "id": signal_id,
            "origin": origin,
            "payload": _string(item["payload"], f"{context}.payload",
                               allow_empty=True),
            "initial_strength": _number(item.get("initial_strength", 1.0),
                                        f"{context}.initial_strength",
                                        minimum=0, maximum=1),
        })

    proposals_data = _array(root.get("proposals", []), "proposals")
    proposals: list[dict[str, Any]] = []
    proposal_ids: set[str] = set()
    for index, value in enumerate(proposals_data):
        context = f"proposals[{index}]"
        item = _object(value, context)
        _keys(item, {"id", "eligible_nodes", "votes", "quorum"},
              {"id", "eligible_nodes", "votes"}, context)
        proposal_id = _string(item["id"], f"{context}.id")
        if proposal_id in proposal_ids:
            raise ScenarioError(f"{context}.id duplicates proposal {proposal_id!r}")
        proposal_ids.add(proposal_id)
        eligible_data = _array(item["eligible_nodes"],
                               f"{context}.eligible_nodes")
        eligible = [
            _string(node_id, f"{context}.eligible_nodes[{eligible_index}]")
            for eligible_index, node_id in enumerate(eligible_data)
        ]
        if len(set(eligible)) != len(eligible):
            raise ScenarioError(f"{context}.eligible_nodes contains duplicates")
        unknown = set(eligible) - node_ids
        if unknown:
            raise ScenarioError(
                f"{context}.eligible_nodes references unknown nodes: "
                f"{', '.join(sorted(unknown))}"
            )
        votes_data = _object(item["votes"], f"{context}.votes")
        votes = {
            _string(node_id, f"{context}.votes key"): _boolean(
                vote, f"{context}.votes[{node_id!r}]"
            )
            for node_id, vote in votes_data.items()
        }
        proposals.append({
            "id": proposal_id,
            "eligible_nodes": eligible,
            "votes": votes,
            "quorum": _number(item.get("quorum", 0.5),
                              f"{context}.quorum", minimum=0,
                              minimum_exclusive=True, maximum=1),
        })

    result = {
        "version": version,
        "seed": seed,
        "nodes": nodes,
        "edges": edges,
        "simulation": simulation,
        "growth": growth,
        "signals": signals,
        "propagation": propagation,
        "proposals": proposals,
    }
    if "calibration" in root:
        result["calibration"] = _validate_calibration(
            root["calibration"], edges, nodes
        )
    if "observations" in root:
        result["observations"] = _validate_observations(root["observations"])
    return result


def run_scenario(document: Any) -> dict[str, Any]:
    """Run a validated scenario and return a JSON-serializable report."""
    scenario = validate_scenario(document)
    network = NetworkSimulation(seed=scenario["seed"])
    for item in scenario["nodes"]:
        network.add_node(NetworkNode(**{
            "node_id": item["id"],
            "x": item["x"],
            "y": item["y"],
            "resource": item["resource"],
            "opted_in": item["opted_in"],
            "resource_capacity": item["resource_capacity"],
            "regeneration_rate": item["regeneration_rate"],
            "role": item["role"],
        }))
    for item in scenario["edges"]:
        network.connect(
            item["source"],
            item["target"],
            max_distance=item["max_distance"],
            consent_required=item["consent_required"],
            reliability=item["reliability"],
            loss=item["loss"],
            latency=item["latency"],
        )
        if item["broken"]:
            network.break_edge(item["source"], item["target"])
    growth_events = []
    repaired_edge_count = 0
    for _ in range(scenario["simulation"]["ticks"]):
        repaired = network.advance_tick(
            repair_cost=scenario["simulation"]["repair_cost"]
        )
        repaired_edge_count += len(repaired)
        grown_edges = network.grow(**scenario["growth"])
        growth_events.extend(
            {
                "tick": network.tick_count,
                "source": edge.source,
                "target": edge.target,
            }
            for edge in grown_edges
        )
    active_edges = network.active_edges()
    signal_reports = []
    eligible_human_endpoints = {
        node.node_id for node in network.nodes.values()
        if node.role == "human_endpoint" and node.opted_in
    }
    for item in scenario["signals"]:
        signal = Signal(
            item["id"], item["origin"], item["payload"],
            item["initial_strength"],
        )
        deliveries = network.propagate(signal, **scenario["propagation"])
        reached_human_endpoints = eligible_human_endpoints & {
            delivery.node_id for delivery in deliveries
        }
        signal_reports.append({
            "signal_id": item["id"],
            "synthetic_human_endpoints_reached": len(reached_human_endpoints),
            "eligible_synthetic_human_endpoints": len(eligible_human_endpoints),
            "synthetic_human_endpoint_coverage": (
                len(reached_human_endpoints) / len(eligible_human_endpoints)
                if eligible_human_endpoints else 0.0
            ),
            "deliveries": [
                {
                    "node_id": delivery.node_id,
                    "hops": delivery.hops,
                    "strength": delivery.strength,
                    "tick": delivery.tick,
                }
                for delivery in deliveries
            ],
        })

    proposal_reports = []
    for item in scenario["proposals"]:
        result = resolve_proposal(
            item["id"],
            item["votes"],
            eligible_nodes=set(item["eligible_nodes"]),
            quorum=item["quorum"],
        )
        proposal_reports.append({
            "proposal_id": result.proposal_id,
            "accepted": result.accepted,
            "participating_nodes": result.participating_nodes,
            "approving_nodes": result.approving_nodes,
            "quorum_met": result.quorum_met,
        })

    components = _connected_components(network)
    report = {
        "schema_version": SCENARIO_VERSION,
        "seed": scenario["seed"],
        "core_inspiration": {
            "literal_scope": (
                "explicit graph roles and simulated message delivery; "
                "no biological or CNS claim"
            ),
            "claims": [
                {
                    "claim": "A tree is a network node",
                    "status": "partial_software_analogue",
                },
                {
                    "claim": "Tree-related antenna effects",
                    "status": "research_hypothesis_not_modeled",
                },
                {
                    "claim": "Plant electrical signals and fungal networks",
                    "status": "not_modeled",
                },
                {
                    "claim": "Non-invasive modem-mounted hand dock",
                    "status": "future_interface_not_implemented_or_tested",
                },
                {
                    "claim": "Direct bark-to-CNS connection",
                    "status": "unsupported_not_modeled",
                },
                {
                    "claim": "Global organic internet",
                    "status": "not_implemented",
                },
            ],
        },
        "simulation": {
            "ticks_run": network.tick_count,
            "repaired_edge_count": repaired_edge_count,
        },
        "network": {
            "node_count": len(network.nodes),
            "edge_count": len(network.edges),
            "active_edge_count": len(active_edges),
            "component_count": len(components),
            "components": components,
            "role_counts": {
                role: sum(node.role == role for node in network.nodes.values())
                for role in NODE_ROLES
            },
            "resources": {
                node_id: network.nodes[node_id].resource
                for node_id in sorted(network.nodes)
            },
        },
        "growth": {
            "new_edge_count": len(growth_events),
            "new_edges": growth_events,
        },
        "signals": signal_reports,
        "proposals": proposal_reports,
    }
    if "calibration" in scenario:
        report["calibration"] = scenario["calibration"]
    if "observations" in scenario:
        report["observations"] = scenario["observations"]
    return report


def _validate_observations(value: Any) -> list[dict[str, Any]]:
    context = "observations"
    records = _array(value, context)
    validated: list[dict[str, Any]] = []
    identifiers: set[str] = set()
    for index, raw in enumerate(records):
        record_context = f"{context}[{index}]"
        item = _object(raw, record_context)
        _keys(
            item,
            {
                "observation_id", "source_component", "measurement_category",
                "evidence_status", "timestamp", "timestamp_basis",
                "units", "measurement_definition", "instrument_id",
                "calibration_status", "experimental_condition",
                "control_condition", "attempts", "successes",
                "environmental_covariates", "uncertainty", "limitations",
                "source_hash",
            },
            {
                "observation_id", "source_component", "measurement_category",
                "evidence_status", "timestamp", "timestamp_basis",
                "units", "measurement_definition", "instrument_id",
                "calibration_status", "experimental_condition",
            },
            record_context,
        )
        observation_id = _string(
            item["observation_id"], f"{record_context}.observation_id"
        )
        if observation_id in identifiers:
            raise ScenarioError(
                f"{record_context}.observation_id duplicates {observation_id!r}"
            )
        identifiers.add(observation_id)
        source_component = _string(
            item["source_component"], f"{record_context}.source_component"
        )
        if source_component not in SOURCE_COMPONENTS:
            raise ScenarioError(
                f"{record_context}.source_component must be one of "
                f"{', '.join(SOURCE_COMPONENTS)}"
            )
        evidence_status = _string(
            item["evidence_status"], f"{record_context}.evidence_status"
        )
        if evidence_status not in EVIDENCE_STATUSES:
            raise ScenarioError(
                f"{record_context}.evidence_status must be one of "
                f"{', '.join(EVIDENCE_STATUSES)}"
            )
        attempts = item.get("attempts")
        successes = item.get("successes")
        if attempts is not None:
            attempts = _integer(
                attempts, f"{record_context}.attempts", minimum=0
            )
        if successes is not None:
            successes = _integer(
                successes, f"{record_context}.successes", minimum=0
            )
        if attempts is not None and successes is not None and successes > attempts:
            raise ScenarioError(
                f"{record_context}.successes cannot exceed attempts"
            )
        covariates = item.get("environmental_covariates", {})
        covariates = _object(
            covariates, f"{record_context}.environmental_covariates"
        )
        source_hash = item.get("source_hash")
        if source_hash is not None:
            source_hash = _string(
                source_hash, f"{record_context}.source_hash"
            )
            if len(source_hash) != 64 or any(
                char not in "0123456789abcdef" for char in source_hash
            ):
                raise ScenarioError(
                    f"{record_context}.source_hash must be a SHA-256 hex digest"
                )
        record = {
            "observation_id": observation_id,
            "source_component": source_component,
            "measurement_category": _string(
                item["measurement_category"],
                f"{record_context}.measurement_category",
            ),
            "evidence_status": evidence_status,
            "timestamp": _string(
                item["timestamp"], f"{record_context}.timestamp"
            ),
            "timestamp_basis": _string(
                item["timestamp_basis"], f"{record_context}.timestamp_basis"
            ),
            "units": _string(item["units"], f"{record_context}.units"),
            "measurement_definition": _string(
                item["measurement_definition"],
                f"{record_context}.measurement_definition",
            ),
            "instrument_id": _string(
                item["instrument_id"], f"{record_context}.instrument_id"
            ),
            "calibration_status": _string(
                item["calibration_status"],
                f"{record_context}.calibration_status",
            ),
            "experimental_condition": _string(
                item["experimental_condition"],
                f"{record_context}.experimental_condition",
            ),
            "control_condition": _string(
                item.get("control_condition", ""),
                f"{record_context}.control_condition",
                allow_empty=True,
            ),
            "environmental_covariates": covariates,
            "uncertainty": _string(
                item.get("uncertainty", ""),
                f"{record_context}.uncertainty",
                allow_empty=True,
            ),
            "limitations": _string(
                item.get("limitations", ""),
                f"{record_context}.limitations",
                allow_empty=True,
            ),
        }
        if attempts is not None:
            record["attempts"] = attempts
        if successes is not None:
            record["successes"] = successes
        if source_hash is not None:
            record["source_hash"] = source_hash
        validated.append(record)
    return validated


def _validate_calibration(
    value: Any,
    edges: list[dict[str, Any]],
    nodes: list[dict[str, Any]],
) -> dict[str, Any]:
    context = "calibration"
    item = _object(value, context)
    _keys(
        item,
        {
            "dataset_sha256", "condition", "minimum_reliability",
            "tick_duration_ms", "distance_rule", "calibrated_edges",
            "uncalibrated_edges",
        },
        {
            "dataset_sha256", "condition", "minimum_reliability",
            "tick_duration_ms", "distance_rule", "calibrated_edges",
            "uncalibrated_edges",
        },
        context,
    )
    digest = _string(item["dataset_sha256"], f"{context}.dataset_sha256")
    if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
        raise ScenarioError(f"{context}.dataset_sha256 must be a SHA-256 hex digest")
    minimum_reliability = _number(
        item["minimum_reliability"], f"{context}.minimum_reliability",
        minimum=0, minimum_exclusive=True, maximum=1,
    )
    tick_duration_ms = _number(
        item["tick_duration_ms"], f"{context}.tick_duration_ms",
        minimum=0, minimum_exclusive=True,
    )
    node_ids = {node["id"] for node in nodes}
    edge_map = {
        frozenset((edge["source"], edge["target"])): edge for edge in edges
    }
    calibrated_data = _array(item["calibrated_edges"],
                             f"{context}.calibrated_edges")
    uncalibrated_data = _array(item["uncalibrated_edges"],
                               f"{context}.uncalibrated_edges")
    calibrated: list[dict[str, Any]] = []
    seen: set[frozenset[str]] = set()
    for index, value in enumerate(calibrated_data):
        record_context = f"{context}.calibrated_edges[{index}]"
        record = _object(value, record_context)
        _keys(
            record,
            {
                "source", "target", "distance_m", "attempts", "successes",
                "latency_ms", "loss_fraction", "measurement_rows",
            },
            {
                "source", "target", "distance_m", "attempts", "successes",
                "latency_ms", "loss_fraction", "measurement_rows",
            },
            record_context,
        )
        source = _string(record["source"], f"{record_context}.source")
        target = _string(record["target"], f"{record_context}.target")
        pair = frozenset((source, target))
        if source == target or source not in node_ids or target not in node_ids:
            raise ScenarioError(f"{record_context} references invalid edge endpoints")
        if pair not in edge_map or pair in seen:
            raise ScenarioError(f"{record_context} references a missing or duplicate edge")
        seen.add(pair)
        distance = _number(record["distance_m"], f"{record_context}.distance_m",
                           minimum=0)
        attempts = _integer(record["attempts"], f"{record_context}.attempts",
                            minimum=1)
        successes = _integer(record["successes"], f"{record_context}.successes",
                             minimum=1)
        if successes > attempts:
            raise ScenarioError(f"{record_context}.successes cannot exceed attempts")
        latency_ms = _number(record["latency_ms"],
                             f"{record_context}.latency_ms", minimum=0)
        loss_fraction = _number(
            record["loss_fraction"], f"{record_context}.loss_fraction",
            minimum=0, maximum=1,
        )
        measurement_rows = _integer(
            record["measurement_rows"], f"{record_context}.measurement_rows",
            minimum=1,
        )
        edge = edge_map[pair]
        try:
            measured_reliability = successes / attempts
        except OverflowError as error:
            raise ScenarioError(f"{record_context} trial counts are too large") from error
        latency_in_ticks = latency_ms / tick_duration_ms
        if not math.isfinite(latency_in_ticks):
            raise ScenarioError(f"{record_context} converted latency must be finite")
        if (
            edge["max_distance"] != distance
            or not math.isclose(edge["reliability"], measured_reliability)
            or not math.isclose(edge["loss"], loss_fraction)
            or edge["latency"] != max(1, math.ceil(latency_in_ticks))
        ):
            raise ScenarioError(
                f"{record_context} does not match the scenario edge parameters"
            )
        if measured_reliability < minimum_reliability:
            raise ScenarioError(
                f"{record_context} is below the calibration reliability threshold"
            )
        calibrated.append({
            "source": source,
            "target": target,
            "distance_m": distance,
            "attempts": attempts,
            "successes": successes,
            "latency_ms": latency_ms,
            "loss_fraction": loss_fraction,
            "measurement_rows": measurement_rows,
        })

    uncalibrated: list[dict[str, str]] = []
    for index, value in enumerate(uncalibrated_data):
        record_context = f"{context}.uncalibrated_edges[{index}]"
        record = _object(value, record_context)
        _keys(record, {"source", "target", "reason"},
              {"source", "target", "reason"}, record_context)
        source = _string(record["source"], f"{record_context}.source")
        target = _string(record["target"], f"{record_context}.target")
        pair = frozenset((source, target))
        if (
            source == target or source not in node_ids or target not in node_ids
            or pair not in edge_map or pair in seen
        ):
            raise ScenarioError(
                f"{record_context} references a missing, invalid, or duplicate edge"
            )
        seen.add(pair)
        uncalibrated.append({
            "source": source,
            "target": target,
            "reason": _string(record["reason"], f"{record_context}.reason"),
        })
    if seen != set(edge_map):
        raise ScenarioError(
            f"{context} must account for every scenario edge exactly once"
        )

    return {
        "dataset_sha256": digest,
        "condition": _string(item["condition"], f"{context}.condition"),
        "minimum_reliability": minimum_reliability,
        "tick_duration_ms": tick_duration_ms,
        "distance_rule": _string(item["distance_rule"],
                                 f"{context}.distance_rule"),
        "calibrated_edges": calibrated,
        "uncalibrated_edges": uncalibrated,
    }


def _connected_components(network: NetworkSimulation) -> list[list[str]]:
    adjacency = {node_id: set() for node_id in network.nodes}
    for edge in network.active_edges():
        adjacency[edge.source].add(edge.target)
        adjacency[edge.target].add(edge.source)
    unseen = set(adjacency)
    components: list[list[str]] = []
    while unseen:
        start = min(unseen)
        component = {start}
        frontier = [start]
        unseen.remove(start)
        while frontier:
            current = frontier.pop()
            for neighbor in adjacency[current] & unseen:
                unseen.remove(neighbor)
                component.add(neighbor)
                frontier.append(neighbor)
        components.append(sorted(component))
    return components


def _object(value: Any, context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ScenarioError(f"{context} must be an object")
    return value


def _array(value: Any, context: str) -> list[Any]:
    if not isinstance(value, list):
        raise ScenarioError(f"{context} must be an array")
    return value


def _keys(
    value: dict[str, Any], allowed: set[str], required: set[str], context: str
) -> None:
    missing = required - value.keys()
    unknown = value.keys() - allowed
    if missing:
        raise ScenarioError(f"{context} is missing: {', '.join(sorted(missing))}")
    if unknown:
        raise ScenarioError(f"{context} has unknown keys: {', '.join(sorted(unknown))}")


def _string(value: Any, context: str, *, allow_empty: bool = False) -> str:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ScenarioError(f"{context} must be a non-empty string")
    return value


def _boolean(value: Any, context: str) -> bool:
    if not isinstance(value, bool):
        raise ScenarioError(f"{context} must be a boolean")
    return value


def _integer(value: Any, context: str, *, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ScenarioError(f"{context} must be an integer")
    if minimum is not None and value < minimum:
        raise ScenarioError(f"{context} must be at least {minimum}")
    return value


def _number(
    value: Any,
    context: str,
    *,
    minimum: float | None = None,
    minimum_exclusive: bool = False,
    maximum: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ScenarioError(f"{context} must be a number")
    try:
        result = float(value)
    except OverflowError as error:
        raise ScenarioError(f"{context} must be finite") from error
    if not math.isfinite(result):
        raise ScenarioError(f"{context} must be finite")
    if minimum is not None and (
        result <= minimum if minimum_exclusive else result < minimum
    ):
        operator = "greater than" if minimum_exclusive else "at least"
        raise ScenarioError(f"{context} must be {operator} {minimum}")
    if maximum is not None and result > maximum:
        raise ScenarioError(f"{context} must be at most {maximum}")
    return result


def demo_scenario() -> dict[str, Any]:
    """Return a fresh built-in scenario with no external data dependencies."""
    return {
        "version": SCENARIO_VERSION,
        "seed": 7,
        "nodes": [
            {
                "id": "tree-relay-north", "x": 0, "y": 0, "resource": 0.8,
                "opted_in": True, "role": "tree_relay",
            },
            {
                "id": "tree-relay-south", "x": 2, "y": 0, "resource": 0.8,
                "opted_in": True, "role": "tree_relay",
            },
            {
                "id": "synthetic-endpoint-a", "x": 1, "y": 0, "resource": 0.8,
                "opted_in": True, "role": "human_endpoint",
            },
            {
                "id": "synthetic-endpoint-b", "x": 3, "y": 0, "resource": 0.8,
                "opted_in": True, "role": "human_endpoint",
            },
        ],
        "edges": [
            {
                "source": "tree-relay-north",
                "target": "tree-relay-south",
                "max_distance": 2.1,
                "reliability": 1.0,
                "loss": 0.1,
                "latency": 2,
            }
        ],
        "simulation": {"ticks": 3, "repair_cost": 0.1},
        "growth": {"radius": 1.1, "resource_cost": 0.1},
        "signals": [
            {
                "id": "demo-alert",
                "origin": "tree-relay-north",
                "payload": "synthetic tree-relay test signal",
            }
        ],
        "propagation": {
            "decay": 0.15,
            "min_strength": 0.1,
            "max_hops": 10,
        },
    }
