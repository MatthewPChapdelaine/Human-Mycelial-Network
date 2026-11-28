import json
import tempfile
import unittest
from pathlib import Path

from mycelial_network import ScenarioError, run_scenario, validate_scenario
from mycelial_network.cli import main


MINIMAL_SCENARIO = {
    "version": 1,
    "seed": 4,
    "nodes": [
        {"id": "north", "x": 0, "y": 0},
        {"id": "south", "x": 1, "y": 0},
        {"id": "remote", "x": 20, "y": 0, "opted_in": False},
    ],
    "growth": {"radius": 2, "resource_cost": 0.1},
    "signals": [{"id": "s1", "origin": "north", "payload": "test"}],
}


class ScenarioTests(unittest.TestCase):
    def test_run_report_is_reproducible_and_contains_connectivity(self):
        first = run_scenario(MINIMAL_SCENARIO)
        second = run_scenario(MINIMAL_SCENARIO)
        self.assertEqual(first, second)
        self.assertEqual(first["network"]["node_count"], 3)
        self.assertEqual(first["network"]["component_count"], 2)
        self.assertEqual(first["signals"][0]["deliveries"][-1]["node_id"], "south")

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
            self.assertEqual(report["schema_version"], 1)


if __name__ == "__main__":
    unittest.main()
