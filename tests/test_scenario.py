import json
import random
import tempfile
import unittest
from pathlib import Path

from mycelial_network import (
    ScenarioError,
    load_scenario,
    run_scenario,
    validate_scenario,
)
from mycelial_network.cli import main


MINIMAL_SCENARIO = {
    "version": 3,
    "seed": 4,
    "nodes": [
        {"id": "north", "x": 0, "y": 0, "opted_in": True},
        {"id": "south", "x": 1, "y": 0, "opted_in": True},
        {"id": "remote", "x": 20, "y": 0, "opted_in": False},
    ],
    "growth": {"radius": 2, "resource_cost": 0.1},
    "signals": [{"id": "s1", "origin": "north", "payload": "test"}],
}


class ScenarioTests(unittest.TestCase):
    def test_v5_observation_metadata_is_validated_and_reported(self):
        scenario = {
            "version": 5,
            "nodes": [
                {
                    "id": "test-front-end",
                    "x": 0,
                    "y": 0,
                    "opted_in": True,
                }
            ],
            "observations": [
                {
                    "observation_id": "simulated-null-001",
                    "source_component": "modem_gateway",
                    "measurement_category": "synthetic touch detection",
                    "evidence_status": "simulated",
                    "timestamp": "relative-t0",
                    "timestamp_basis": "relative to fixture activation",
                    "units": "count",
                    "measurement_definition": "number of dock detections",
                    "instrument_id": "offline-mock-1",
                    "calibration_status": "not applicable",
                    "experimental_condition": "simulated no-input",
                    "control_condition": "simulated touch",
                    "attempts": 10,
                    "successes": 0,
                    "environmental_covariates": {"fixture": "isolated"},
                    "uncertainty": "synthetic result",
                    "limitations": "does not test physical hardware",
                }
            ],
        }
        report = run_scenario(scenario)
        self.assertEqual(report["schema_version"], 5)
        self.assertEqual(
            report["observations"][0]["evidence_status"], "simulated"
        )
        self.assertEqual(report["observations"][0]["successes"], 0)

    def test_v5_observation_metadata_rejects_malformed_data(self):
        scenario = {
            "version": 5,
            "nodes": [{"id": "n", "x": 0, "y": 0}],
            "observations": [
                {
                    "observation_id": "bad-evidence",
                    "source_component": "hand_dock",
                    "measurement_category": "test",
                    "evidence_status": "measured",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "timestamp_basis": "UTC",
                    "units": "unitless",
                    "measurement_definition": "mock detection",
                    "instrument_id": "mock",
                    "calibration_status": "uncalibrated",
                    "experimental_condition": "touch",
                }
            ],
        }
        with self.assertRaisesRegex(ScenarioError, "evidence_status"):
            validate_scenario(scenario)

    def test_v4_calibration_scenario_remains_supported(self):
        scenario = json.loads(json.dumps(MINIMAL_SCENARIO))
        scenario["version"] = 4
        self.assertEqual(validate_scenario(scenario)["version"], 4)

    def test_run_report_is_reproducible_and_contains_connectivity(self):
        first = run_scenario(MINIMAL_SCENARIO)
        second = run_scenario(MINIMAL_SCENARIO)
        self.assertEqual(first, second)
        self.assertEqual(first["network"]["node_count"], 3)
        self.assertEqual(first["network"]["component_count"], 2)
        self.assertEqual(first["signals"][0]["deliveries"][-1]["node_id"], "south")

    def test_seed_reproduces_probabilistic_link_delivery(self):
        scenario = json.loads(json.dumps(MINIMAL_SCENARIO))
        scenario["edges"] = [{
            "source": "north", "target": "south", "max_distance": 2,
            "reliability": 0.4,
        }]
        self.assertEqual(run_scenario(scenario), run_scenario(scenario))

    def test_rejects_unknown_keys_and_invalid_references(self):
        scenario = dict(MINIMAL_SCENARIO, typo=True)
        with self.assertRaisesRegex(ScenarioError, "unknown keys"):
            validate_scenario(scenario)

        scenario = dict(MINIMAL_SCENARIO)
        scenario["signals"] = [{"id": "bad", "origin": "missing", "payload": ""}]
        with self.assertRaisesRegex(ScenarioError, "unknown node"):
            validate_scenario(scenario)

    def test_rejects_non_finite_numbers_and_boolean_seed(self):
        scenario = dict(MINIMAL_SCENARIO, seed=True)
        with self.assertRaisesRegex(ScenarioError, "seed must be an integer"):
            validate_scenario(scenario)

        scenario = dict(MINIMAL_SCENARIO)
        scenario["nodes"] = [{"id": "bad", "x": float("nan"), "y": 0}]
        with self.assertRaisesRegex(ScenarioError, "must be finite"):
            validate_scenario(scenario)

    def test_cli_validates_and_writes_json_report(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            scenario_path = Path(temporary_directory) / "scenario.json"
            report_path = Path(temporary_directory) / "report.json"
            scenario_path.write_text(json.dumps(MINIMAL_SCENARIO), encoding="utf-8")
            self.assertEqual(main(["validate", str(scenario_path)]), 0)
            self.assertEqual(
                main(["run", str(scenario_path), "--output", str(report_path)]), 0
            )
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], 5)

    def test_schema_requires_explicit_opt_in_by_default(self):
        scenario = dict(MINIMAL_SCENARIO)
        scenario["nodes"] = [{"id": "north", "x": 0, "y": 0}]
        scenario["signals"] = [
            {"id": "s1", "origin": "north", "payload": "test"}
        ]
        report = run_scenario(scenario)
        self.assertEqual(report["signals"][0]["deliveries"], [])

    def test_synthetic_endpoint_coverage_excludes_opted_out_endpoints(self):
        scenario = {
            "version": 3,
            "simulation": {"ticks": 0},
            "nodes": [
                {
                    "id": "tree", "x": 0, "y": 0, "opted_in": True,
                    "role": "tree_relay",
                },
                {
                    "id": "endpoint-on", "x": 1, "y": 0, "opted_in": True,
                    "role": "human_endpoint",
                },
                {
                    "id": "endpoint-off", "x": 1, "y": 1, "opted_in": False,
                    "role": "human_endpoint",
                },
            ],
            "edges": [{
                "source": "tree", "target": "endpoint-on", "max_distance": 2,
            }],
            "signals": [{"id": "test", "origin": "tree", "payload": "synthetic"}],
        }
        report = run_scenario(scenario)
        signal = report["signals"][0]
        self.assertEqual(signal["eligible_synthetic_human_endpoints"], 1)
        self.assertEqual(signal["synthetic_human_endpoints_reached"], 1)
        self.assertEqual(signal["synthetic_human_endpoint_coverage"], 1.0)
        self.assertEqual(report["network"]["role_counts"]["tree_relay"], 1)

    def test_rejects_unknown_node_roles(self):
        scenario = json.loads(json.dumps(MINIMAL_SCENARIO))
        scenario["nodes"][0]["role"] = "neural_interface"
        with self.assertRaisesRegex(ScenarioError, "role must be one of"):
            validate_scenario(scenario)

    def test_rejects_previous_schema_versions(self):
        scenario = json.loads(json.dumps(MINIMAL_SCENARIO))
        scenario["version"] = 2
        with self.assertRaisesRegex(ScenarioError, "unsupported scenario version 2"):
            validate_scenario(scenario)

    def test_report_makes_core_inspiration_claim_scope_explicit(self):
        report = run_scenario(MINIMAL_SCENARIO)
        inspiration = report["core_inspiration"]
        statuses = {
            item["claim"]: item["status"]
            for item in inspiration["claims"]
        }
        self.assertEqual(
            statuses["A tree is a network node"],
            "partial_software_analogue",
        )
        self.assertEqual(
            statuses["Direct bark-to-CNS connection"],
            "unsupported_not_modeled",
        )
        self.assertIn("no biological or CNS claim", inspiration["literal_scope"])

    def test_bundled_tree_relay_hypothesis_reports_synthetic_coverage(self):
        scenario_path = (
            Path(__file__).parent.parent
            / "examples"
            / "scenarios"
            / "tree-relay-hypothesis.json"
        )
        report = run_scenario(load_scenario(scenario_path))
        signal = report["signals"][0]
        self.assertEqual(report["network"]["role_counts"]["tree_relay"], 2)
        self.assertEqual(signal["eligible_synthetic_human_endpoints"], 2)
        self.assertIn(signal["synthetic_human_endpoint_coverage"], (0, 0.5, 1))

    def test_rejects_resource_capacity_below_initial_resource(self):
        scenario = dict(MINIMAL_SCENARIO)
        scenario["nodes"] = [{
            "id": "north", "x": 0, "y": 0, "resource": 0.8,
            "resource_capacity": 0.5,
        }]
        with self.assertRaisesRegex(ScenarioError, "at least resource"):
            validate_scenario(scenario)

    def test_scenario_ticks_repair_broken_edges(self):
        scenario = {
            "version": 3,
            "simulation": {"ticks": 1, "repair_cost": 0.1},
            "nodes": [
                {"id": "a", "x": 0, "y": 0, "opted_in": True, "resource": 0},
                {"id": "b", "x": 1, "y": 0, "opted_in": True, "resource": 0},
            ],
            "edges": [{
                "source": "a", "target": "b", "max_distance": 2,
                "broken": True,
            }],
            "growth": {"radius": 0},
            "signals": [{"id": "s", "origin": "a", "payload": "test"}],
        }
        report = run_scenario(scenario)
        self.assertEqual(report["simulation"]["repaired_edge_count"], 1)
        self.assertEqual(
            [item["node_id"] for item in report["signals"][0]["deliveries"]],
            ["a", "b"],
        )

    def test_seeded_malformed_scenario_inputs_raise_validation_errors(self):
        rng = random.Random(17)
        invalid_values = {
            "x": [True, None, [], {}, "not-a-number", float("inf")],
            "opted_in": [1, None, [], {}, "true"],
            "reliability": [True, None, [], {}, "0.5", 1.5, float("inf")],
        }
        for _ in range(60):
            scenario = json.loads(json.dumps(MINIMAL_SCENARIO))
            field = rng.choice(tuple(invalid_values))
            invalid = rng.choice(invalid_values[field])
            if field == "reliability":
                scenario["edges"] = [{
                    "source": "north", "target": "south",
                    "max_distance": 2, "reliability": invalid,
                }]
            else:
                scenario["nodes"][0][field] = invalid
            with self.subTest(field=field, value=repr(invalid)):
                with self.assertRaises(ScenarioError):
                    validate_scenario(scenario)


if __name__ == "__main__":
    unittest.main()
