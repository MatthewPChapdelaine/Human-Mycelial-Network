"""Import measured link trials into a scenario without extrapolating data."""

from __future__ import annotations

import csv
import hashlib
import io
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from .scenario import SCENARIO_VERSION, validate_scenario

MEASUREMENT_COLUMNS = (
    "source",
    "target",
    "condition",
    "distance_m",
    "attempts",
    "successes",
    "latency_ms",
    "loss_fraction",
)


class MeasurementError(ValueError):
    """Raised when measurement data cannot safely calibrate a scenario."""


def calibrate_scenario(
    document: Any,
    measurements_path: str | Path,
    *,
    condition: str,
    minimum_reliability: float,
    tick_duration_ms: float,
) -> dict[str, Any]:
    """Return a scenario with matching links calibrated from repeated trials.

    The furthest consecutive tested distance meeting the reliability threshold
    is used. Link metrics come only from trials at that distance.
    """
    scenario = validate_scenario(document)

    if not isinstance(condition, str) or not condition.strip():
        raise MeasurementError("condition must be a non-empty string")
    condition = condition.strip()
    if not _is_finite_number(minimum_reliability) or not (
        0 < minimum_reliability <= 1
    ):
        raise MeasurementError("minimum_reliability must be in (0, 1]")
    if not _is_finite_number(tick_duration_ms) or tick_duration_ms <= 0:
        raise MeasurementError("tick_duration_ms must be finite and positive")

    path = Path(measurements_path)
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise MeasurementError(f"cannot read measurement CSV {path}: {error}") from error

    reader = csv.DictReader(io.StringIO(text, newline=""))
    if reader.fieldnames is None:
        raise MeasurementError("measurement CSV must have a header")
    if tuple(reader.fieldnames) != MEASUREMENT_COLUMNS:
        raise MeasurementError(
            "measurement CSV header must be exactly: "
            + ",".join(MEASUREMENT_COLUMNS)
        )

    scenario_edges = {
        tuple(sorted((edge["source"], edge["target"]))): edge
        for edge in scenario["edges"]
    }
    node_ids = {node["id"] for node in scenario["nodes"]}
    grouped: dict[tuple[str, str], dict[float, dict[str, float | int]]] = (
        defaultdict(dict)
    )
    selected_rows = 0

    for line_number, row in enumerate(reader, start=2):
        context = f"measurement CSV line {line_number}"
        if None in row or any(value is None for value in row.values()):
            raise MeasurementError(f"{context} has an invalid number of columns")
        source = _required_text(row["source"], f"{context}.source")
        target = _required_text(row["target"], f"{context}.target")
        row_condition = _required_text(row["condition"], f"{context}.condition")
        if source == target:
            raise MeasurementError(f"{context} must describe two different nodes")
        if source not in node_ids or target not in node_ids:
            raise MeasurementError(f"{context} references an unknown scenario node")

        distance = _csv_number(row["distance_m"], f"{context}.distance_m")
        if distance < 0:
            raise MeasurementError(f"{context}.distance_m must be non-negative")
        attempts = _csv_integer(row["attempts"], f"{context}.attempts", minimum=1)
        successes = _csv_integer(row["successes"], f"{context}.successes", minimum=0)
        if successes > attempts:
            raise MeasurementError(f"{context}.successes cannot exceed attempts")

        latency_text = row["latency_ms"].strip()
        loss_text = row["loss_fraction"].strip()
        if successes:
            latency = _csv_number(latency_text, f"{context}.latency_ms")
            loss = _csv_number(loss_text, f"{context}.loss_fraction")
            if latency < 0:
                raise MeasurementError(f"{context}.latency_ms must be non-negative")
            if not 0 <= loss <= 1:
                raise MeasurementError(f"{context}.loss_fraction must be in [0, 1]")
        else:
            if latency_text or loss_text:
                raise MeasurementError(
                    f"{context}: latency_ms and loss_fraction must be blank "
                    "when successes is zero"
                )
            latency = loss = 0.0

        if row_condition != condition:
            continue
        selected_rows += 1
        pair = tuple(sorted((source, target)))
        if pair not in scenario_edges:
            raise MeasurementError(
                f"{context} has no matching scenario edge "
                f"{pair[0]!r}--{pair[1]!r}"
            )
        bucket = grouped[pair].setdefault(
            distance,
            {
                "attempts": 0,
                "successes": 0,
                "latency_weighted_sum": 0.0,
                "loss_weighted_sum": 0.0,
                "rows": 0,
            },
        )
        bucket["attempts"] += attempts
        bucket["successes"] += successes
        bucket["latency_weighted_sum"] += latency * successes
        bucket["loss_weighted_sum"] += loss * successes
        bucket["rows"] += 1

    if not selected_rows:
        raise MeasurementError(
            f"measurement CSV contains no rows for condition {condition!r}"
        )

    calibrated_edges: list[dict[str, Any]] = []
    uncalibrated_edges: list[dict[str, str]] = []
    for pair, edge in scenario_edges.items():
        distances = grouped.get(pair)
        if not distances:
            uncalibrated_edges.append({
                "source": edge["source"],
                "target": edge["target"],
                "reason": "no selected-condition measurements",
            })
            continue

        selected_distance: float | None = None
        for distance in sorted(distances):
            bucket = distances[distance]
            try:
                reliability = bucket["successes"] / bucket["attempts"]
            except OverflowError as error:
                raise MeasurementError(
                    f"trial counts for {pair[0]!r}--{pair[1]!r} are too large"
                ) from error
            if reliability < minimum_reliability:
                break
            selected_distance = distance

        if selected_distance is None:
            uncalibrated_edges.append({
                "source": edge["source"],
                "target": edge["target"],
                "reason": "no tested distance met the reliability threshold",
            })
            continue

        bucket = distances[selected_distance]
        successes = int(bucket["successes"])
        latency_ms = bucket["latency_weighted_sum"] / successes
        loss_fraction = bucket["loss_weighted_sum"] / successes
        latency_in_ticks = latency_ms / tick_duration_ms
        if not math.isfinite(latency_in_ticks):
            raise MeasurementError("converted latency must be finite")
        latency_ticks = max(1, math.ceil(latency_in_ticks))
        edge.update({
            "max_distance": selected_distance,
            "reliability": successes / int(bucket["attempts"]),
            "loss": loss_fraction,
            "latency": latency_ticks,
        })
        calibrated_edges.append({
            "source": edge["source"],
            "target": edge["target"],
            "distance_m": selected_distance,
            "attempts": int(bucket["attempts"]),
            "successes": successes,
            "latency_ms": latency_ms,
            "loss_fraction": loss_fraction,
            "measurement_rows": int(bucket["rows"]),
        })

    scenario["version"] = SCENARIO_VERSION
    scenario["calibration"] = {
        "dataset_sha256": hashlib.sha256(raw).hexdigest(),
        "condition": condition,
        "minimum_reliability": float(minimum_reliability),
        "tick_duration_ms": float(tick_duration_ms),
        "distance_rule": (
            "furthest consecutive tested distance meeting the threshold; "
            "no metric interpolation or distance extrapolation; in-range "
            "reachability remains a simulator assumption"
        ),
        "calibrated_edges": calibrated_edges,
        "uncalibrated_edges": uncalibrated_edges,
    }
    return validate_scenario(scenario)


def _required_text(value: str, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise MeasurementError(f"{context} must be a non-empty string")
    return value.strip()


def _is_finite_number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _csv_number(value: str, context: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise MeasurementError(f"{context} must be a finite number") from error
    if not math.isfinite(number):
        raise MeasurementError(f"{context} must be a finite number")
    return number


def _csv_integer(value: str, context: str, *, minimum: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError) as error:
        raise MeasurementError(f"{context} must be an integer") from error
    if str(number) != value.strip() or number < minimum:
        raise MeasurementError(f"{context} must be an integer at least {minimum}")
    return number
