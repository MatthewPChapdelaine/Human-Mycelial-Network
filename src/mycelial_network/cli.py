"""Command-line interface for scenario validation and simulation."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Sequence

from .interchange import (
    InterchangeError,
    load_edge_list,
    load_graphml,
    write_edge_list,
    write_graphml,
)
from .measurements import MeasurementError, calibrate_scenario
from .scenario import ScenarioError, demo_scenario, load_scenario, run_scenario


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mycelial-network",
        description=(
            "Run reproducible, in-memory simulations of hypothetical "
            "tree-relay networks."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {_package_version()}",
    )
    commands = parser.add_subparsers(dest="command")

    validate_parser = commands.add_parser(
        "validate", help="validate a scenario JSON file without running it"
    )
    validate_parser.add_argument("scenario", type=Path)

    run_parser = commands.add_parser(
        "run", help="run a scenario and emit its JSON report"
    )
    run_parser.add_argument("scenario", type=Path)
    run_parser.add_argument(
        "--output", "-o", default="-", metavar="PATH",
        help="write the JSON report to PATH instead of stdout (default: -)",
    )

    calibrate_parser = commands.add_parser(
        "calibrate",
        help="apply measured link trials to a scenario and write a new scenario",
    )
    calibrate_parser.add_argument("scenario", type=Path)
    calibrate_parser.add_argument("measurements", type=Path)
    calibrate_parser.add_argument("--condition", required=True)
    calibrate_parser.add_argument(
        "--minimum-reliability", type=float, default=0.95,
        help="minimum measured delivery fraction required at a tested distance",
    )
    calibrate_parser.add_argument(
        "--tick-duration-ms", type=float, required=True,
        help="real-time duration represented by one simulation tick",
    )
    calibrate_parser.add_argument(
        "--output", "-o", required=True, type=Path,
        help="write the calibrated scenario to PATH (input is never overwritten implicitly)",
    )

    commands.add_parser("demo", help="run a small built-in demonstration")
    graphml_parser = commands.add_parser(
        "graphml-to-edge-list", help="convert GraphML to node and edge CSV files"
    )
    graphml_parser.add_argument("graphml", type=Path)
    graphml_parser.add_argument("nodes_csv", type=Path)
    graphml_parser.add_argument("edges_csv", type=Path)

    edge_list_parser = commands.add_parser(
        "edge-list-to-graphml", help="convert node and edge CSV files to GraphML"
    )
    edge_list_parser.add_argument("nodes_csv", type=Path)
    edge_list_parser.add_argument("edges_csv", type=Path)
    edge_list_parser.add_argument("graphml", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        args = ["demo"]
    parser = build_parser()
    options = parser.parse_args(args)
    try:
        if options.command == "validate":
            scenario = load_scenario(options.scenario)
            print(
                f"Valid scenario: {options.scenario} "
                f"(schema version {scenario['version']})"
            )
            return 0
        if options.command == "run":
            scenario = load_scenario(options.scenario)
            report = run_scenario(scenario)
            rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
            if options.output == "-":
                print(rendered)
            else:
                Path(options.output).write_text(rendered + "\n", encoding="utf-8")
            return 0
        if options.command == "calibrate":
            scenario = load_scenario(options.scenario)
            calibrated = calibrate_scenario(
                scenario,
                options.measurements,
                condition=options.condition,
                minimum_reliability=options.minimum_reliability,
                tick_duration_ms=options.tick_duration_ms,
            )
            options.output.write_text(
                json.dumps(calibrated, indent=2, sort_keys=True, allow_nan=False)
                + "\n",
                encoding="utf-8",
            )
            return 0
        if options.command == "demo":
            report = run_scenario(demo_scenario())
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
            return 0
        if options.command == "graphml-to-edge-list":
            network = load_graphml(options.graphml)
            write_edge_list(network, options.nodes_csv, options.edges_csv)
            return 0
        if options.command == "edge-list-to-graphml":
            network = load_edge_list(options.nodes_csv, options.edges_csv)
            write_graphml(network, options.graphml)
            return 0
        parser.print_help()
        return 0
    except (OSError, ScenarioError, InterchangeError, MeasurementError) as error:
        print(f"{parser.prog}: error: {error}", file=sys.stderr)
        return 2


def _package_version() -> str:
    try:
        return version("mycelial-network")
    except PackageNotFoundError:
        return "0.3.0"


if __name__ == "__main__":
    raise SystemExit(main())
