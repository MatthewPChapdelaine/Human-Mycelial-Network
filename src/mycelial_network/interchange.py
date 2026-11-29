"""GraphML and CSV edge-list import/export helpers."""

from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .models import NetworkNode
from .simulation import NetworkSimulation

GRAPHML_NS = "http://graphml.graphdrawing.org/xmlns"
_Q = f"{{{GRAPHML_NS}}}"


class InterchangeError(ValueError):
    """Raised when an interchange file cannot represent a valid network."""


def load_graphml(path: str | Path) -> NetworkSimulation:
    """Load an undirected GraphML graph and its supported node/link attributes."""
    source = Path(path)
    try:
        root = ET.parse(source).getroot()
    except (OSError, ET.ParseError, UnicodeError) as error:
        raise InterchangeError(f"cannot read GraphML {source}: {error}") from error
    if _local_name(root.tag) != "graphml":
        raise InterchangeError("document root must be graphml")

    keys: dict[str, tuple[str, str]] = {}
    for element in root:
        if _local_name(element.tag) != "key":
            continue
        key_id = element.get("id")
        name = element.get("attr.name")
        target = element.get("for", "all")
        if key_id and name and target in ("all", "node", "edge"):
            keys[key_id] = (target, name)

    graphs = [item for item in root if _local_name(item.tag) == "graph"]
    if len(graphs) != 1:
        raise InterchangeError("GraphML must contain exactly one graph")
    graph = graphs[0]
    if graph.get("edgedefault", "undirected") != "undirected":
        raise InterchangeError("directed GraphML graphs are not supported")
    if any(
        _local_name(element.tag) == "edge" and element.get("directed") == "true"
        for element in graph
    ):
        raise InterchangeError("directed GraphML edges are not supported")

    network = NetworkSimulation()
    for element in graph:
        if _local_name(element.tag) != "node":
            continue
        node_id = element.get("id")
        if not node_id:
            raise InterchangeError("GraphML node is missing its id")
        data = _data(element, keys, "node")
        try:
            network.add_node(NetworkNode(
                node_id=node_id,
                x=_float(data.get("x", "0"), "node x"),
                y=_float(data.get("y", "0"), "node y"),
                resource=_float(data.get("resource", "1"), "node resource"),
                opted_in=_bool(data.get("opted_in", "false"), "node opted_in"),
                resource_capacity=_float(
                    data.get("resource_capacity", "1"), "node resource_capacity"
                ),
                regeneration_rate=_float(
                    data.get("regeneration_rate", "0.1"),
                    "node regeneration_rate",
                ),
                role=data.get("role", "generic"),
            ))
        except ValueError as error:
            raise InterchangeError(
                f"invalid GraphML node {node_id!r}: {error}"
            ) from error

    for element in graph:
        if _local_name(element.tag) != "edge":
            continue
        first, second = element.get("source"), element.get("target")
        if not first or not second:
            raise InterchangeError("GraphML edge must have source and target")
        data = _data(element, keys, "edge")
        try:
            edge = network.connect(
                first,
                second,
                max_distance=_float(data.get("max_distance", "1"), "max_distance"),
                consent_required=_bool(
                    data.get("consent_required", "true"), "consent_required"
                ),
                reliability=_float(data.get("reliability", "1"), "reliability"),
                loss=_float(data.get("loss", "0"), "loss"),
                latency=_int(data.get("latency", "1"), "latency"),
            )
            edge.broken = _bool(data.get("broken", "false"), "broken")
        except ValueError as error:
            raise InterchangeError(
                f"invalid GraphML edge {first!r}--{second!r}: {error}"
            ) from error
    return network


def write_graphml(network: NetworkSimulation, path: str | Path) -> None:
    """Write all nodes and links to a GraphML file."""
    ET.register_namespace("", GRAPHML_NS)
    root = ET.Element(_Q + "graphml")
    node_fields = (
        ("x", "double"), ("y", "double"), ("resource", "double"),
        ("opted_in", "boolean"), ("resource_capacity", "double"),
        ("regeneration_rate", "double"), ("role", "string"),
    )
    edge_fields = (
        ("max_distance", "double"), ("consent_required", "boolean"),
        ("reliability", "double"), ("loss", "double"),
        ("latency", "int"), ("broken", "boolean"),
    )
    keys: dict[tuple[str, str], str] = {}
    for target, fields in (("node", node_fields), ("edge", edge_fields)):
        for index, (name, value_type) in enumerate(fields):
            key_id = f"{target}_{index}"
            keys[(target, name)] = key_id
            ET.SubElement(root, _Q + "key", {
                "id": key_id,
                "for": target,
                "attr.name": name,
                "attr.type": value_type,
            })

    graph = ET.SubElement(
        root, _Q + "graph", {"id": "network", "edgedefault": "undirected"}
    )
    for node_id in sorted(network.nodes):
        node = network.nodes[node_id]
        element = ET.SubElement(graph, _Q + "node", {"id": node_id})
        values = {
            "x": node.x, "y": node.y, "resource": node.resource,
            "opted_in": str(node.opted_in).lower(),
            "resource_capacity": node.resource_capacity,
            "regeneration_rate": node.regeneration_rate,
            "role": node.role,
        }
        for name, value in values.items():
            _write_data(element, keys[("node", name)], value)

    for edge in sorted(
        network.edges.values(), key=lambda item: (item.source, item.target)
    ):
        element = ET.SubElement(graph, _Q + "edge", {
            "source": edge.source, "target": edge.target,
        })
        values = {
            "max_distance": edge.max_distance,
            "consent_required": str(edge.consent_required).lower(),
            "reliability": edge.reliability, "loss": edge.loss,
            "latency": edge.latency, "broken": str(edge.broken).lower(),
        }
        for name, value in values.items():
            _write_data(element, keys[("edge", name)], value)

    Path(path).write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True))


def load_edge_list(
    nodes_path: str | Path, edges_path: str | Path
) -> NetworkSimulation:
    """Load node and edge CSV files using the columns emitted by this module."""
    network = NetworkSimulation()
    for row_number, row in enumerate(
        _read_csv(nodes_path, {"id", "x", "y"}), start=2
    ):
        try:
            network.add_node(NetworkNode(
                node_id=_required(row, "id"),
                x=_float(_required(row, "x"), "x"),
                y=_float(_required(row, "y"), "y"),
                resource=_float(row.get("resource") or "1", "resource"),
                opted_in=_bool(row.get("opted_in") or "false", "opted_in"),
                resource_capacity=_float(
                    row.get("resource_capacity") or "1", "resource_capacity"
                ),
                regeneration_rate=_float(
                    row.get("regeneration_rate") or "0.1", "regeneration_rate"
                ),
                role=row.get("role") or "generic",
            ))
        except ValueError as error:
            raise InterchangeError(f"{nodes_path}:{row_number}: {error}") from error

    for row_number, row in enumerate(
        _read_csv(edges_path, {"source", "target", "max_distance"}), start=2
    ):
        first, second = row.get("source", ""), row.get("target", "")
        try:
            edge = network.connect(
                _required(row, "source"),
                _required(row, "target"),
                max_distance=_float(_required(row, "max_distance"), "max_distance"),
                consent_required=_bool(
                    row.get("consent_required") or "true", "consent_required"
                ),
                reliability=_float(row.get("reliability") or "1", "reliability"),
                loss=_float(row.get("loss") or "0", "loss"),
                latency=_int(row.get("latency") or "1", "latency"),
            )
            edge.broken = _bool(row.get("broken") or "false", "broken")
        except ValueError as error:
            raise InterchangeError(
                f"{edges_path}:{row_number} ({first}--{second}): {error}"
            ) from error
    return network


def write_edge_list(
    network: NetworkSimulation,
    nodes_path: str | Path,
    edges_path: str | Path,
) -> None:
    """Write nodes and links as separate CSV edge-list files."""
    node_fields = (
        "id", "x", "y", "resource", "opted_in", "resource_capacity",
        "regeneration_rate", "role",
    )
    edge_fields = (
        "source", "target", "max_distance", "consent_required",
        "reliability", "loss", "latency", "broken",
    )
    with Path(nodes_path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=node_fields)
        writer.writeheader()
        for node_id in sorted(network.nodes):
            node = network.nodes[node_id]
            writer.writerow({
                "id": node.node_id, "x": node.x, "y": node.y,
                "resource": node.resource, "opted_in": node.opted_in,
                "resource_capacity": node.resource_capacity,
                "regeneration_rate": node.regeneration_rate,
                "role": node.role,
            })
    with Path(edges_path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=edge_fields)
        writer.writeheader()
        for edge in sorted(
            network.edges.values(), key=lambda item: (item.source, item.target)
        ):
            writer.writerow({
                "source": edge.source, "target": edge.target,
                "max_distance": edge.max_distance,
                "consent_required": edge.consent_required,
                "reliability": edge.reliability, "loss": edge.loss,
                "latency": edge.latency, "broken": edge.broken,
            })


def _read_csv(
    path: str | Path, required_headers: set[str]
) -> list[dict[str, str]]:
    try:
        with Path(path).open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames is None:
                raise InterchangeError(f"{path}: missing CSV header")
            if len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise InterchangeError(f"{path}: duplicate CSV column names")
            missing = required_headers - set(reader.fieldnames)
            if missing:
                raise InterchangeError(
                    f"{path}: missing CSV columns: {', '.join(sorted(missing))}"
                )
            rows = list(reader)
            if any(None in row for row in rows):
                raise InterchangeError(f"{path}: row has more values than columns")
            return rows
    except (OSError, csv.Error, UnicodeError) as error:
        raise InterchangeError(f"cannot read CSV {path}: {error}") from error


def _data(
    element: ET.Element, keys: dict[str, tuple[str, str]], target: str
) -> dict[str, str]:
    values = {}
    for item in element:
        if _local_name(item.tag) != "data":
            continue
        key = item.get("key")
        if key not in keys:
            continue
        key_target, name = keys[key]
        if key_target in ("all", target):
            values[name] = item.text or ""
    return values


def _write_data(element: ET.Element, key: str, value: Any) -> None:
    item = ET.SubElement(element, _Q + "data", {"key": key})
    item.text = str(value)


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _required(row: dict[str, str], field: str) -> str:
    value = row.get(field)
    if value is None or not value.strip():
        raise InterchangeError(f"missing required column value {field!r}")
    return value.strip()


def _float(value: str, field: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise InterchangeError(f"{field} must be a number") from error


def _int(value: str, field: str) -> int:
    try:
        result = int(value)
    except (TypeError, ValueError) as error:
        raise InterchangeError(f"{field} must be an integer") from error
    return result


def _bool(value: str, field: str) -> bool:
    if value.lower() not in ("true", "false"):
        raise InterchangeError(f"{field} must be true or false")
    return value.lower() == "true"
