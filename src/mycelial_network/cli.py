"""Command-line interface for scenario validation and simulation."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Sequence

from .scenario import ScenarioError, demo_scenario, load_scenario, run_scenario


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mycelial-network",
        description="Run reproducible, in-memory community-network simulations.",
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

    commands.add_parser("demo", help="run a small built-in demonstration")
    commands.add_parser("desktop", help="open the graphical desktop application")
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
        if options.command == "demo":
            report = run_scenario(demo_scenario())
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
            return 0
        if options.command == "desktop":
            from .desktop import main as desktop_main

            return desktop_main()
        parser.print_help()
        return 0
    except (OSError, ScenarioError) as error:
        print(f"{parser.prog}: error: {error}", file=sys.stderr)
        return 2


def _package_version() -> str:
    try:
        return version("mycelial-network")
    except PackageNotFoundError:
        return "0.1.0"


if __name__ == "__main__":
    raise SystemExit(main())
