import csv
import json
import tempfile
import unittest
from pathlib import Path

from mycelial_network import (
    MeasurementError,
    calibrate_scenario,
    run_scenario,
    validate_scenario,
)
from mycelial_network.cli import main
from mycelial_network.measurements import MEASUREMENT_COLUMNS


SCENARIO = {
    "version": 3,
    "nodes": [
        {"id": "tree", "x": 0, "y": 0, "opted_in": True, "role": "tree_relay"},
        {"id": "relay", "x": 0, "y": 0, "opted_in": True},
    ],
    "edges": [{
        "source": "tree", "target": "relay", "max_distance": 99,
        "reliability": 0.4, "loss": 0.7, "latency": 9,
    }],
}

ROWS = [
    ["tree", "relay", "living_tree", 1, 10, 10, 100, 0.1],
    ["tree", "relay", "living_tree", 2, 10, 10, 100, 0.1],
    ["tree", "relay", "living_tree", 2, 10, 9, 400, 0.3],
    ["tree", "relay", "living_tree", 3, 20, 10, 500, 0.4],
    ["tree", "relay", "living_tree", 4, 10, 10, 500, 0.4],
    ["tree", "relay", "dead_wood", 2, 10, 10, 150, 0.15],
]


class MeasurementCalibrationTests(unittest.TestCase):
    def write_measurements(self, path, rows=ROWS):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(MEASUREMENT_COLUMNS)
            writer.writerows(rows)

    def test_calibration_uses_furthest_consecutive_passing_distance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            self.write_measurements(path)

            scenario = calibrate_scenario(
                SCENARIO,
                path,
                condition="living_tree",
                minimum_reliability=0.9,
                tick_duration_ms=100,
            )

        edge = scenario["edges"][0]
        self.assertEqual(scenario["version"], 4)
        self.assertEqual(edge["max_distance"], 2)
        self.assertEqual(edge["reliability"], 0.95)
        self.assertAlmostEqual(edge["loss"], (0.1 * 10 + 0.3 * 9) / 19)
        self.assertEqual(edge["latency"], 3)
        calibration = scenario["calibration"]
        self.assertEqual(calibration["condition"], "living_tree")
        self.assertEqual(len(calibration["calibrated_edges"]), 1)
        self.assertEqual(calibration["calibrated_edges"][0]["attempts"], 20)
        self.assertEqual(calibration["calibrated_edges"][0]["successes"], 19)
        self.assertEqual(calibration["calibrated_edges"][0]["measurement_rows"], 2)
        self.assertEqual(len(calibration["uncalibrated_edges"]), 0)

    def test_failed_nearest_distance_does_not_claim_a_range(self):
        rows = [ROWS[3], ROWS[5]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            self.write_measurements(path, rows)

            scenario = calibrate_scenario(
                SCENARIO,
                path,
                condition="living_tree",
                minimum_reliability=0.9,
                tick_duration_ms=100,
            )

        self.assertEqual(scenario["edges"][0]["max_distance"], 99)
        self.assertEqual(scenario["calibration"]["calibrated_edges"], [])
        self.assertEqual(
            scenario["calibration"]["uncalibrated_edges"][0]["reason"],
            "no tested distance met the reliability threshold",
        )

    def test_rejects_malformed_measurements(self):
        invalid_cases = [
            [["tree", "relay", "living_tree", 1, 2, 3, 10, 0.1]],
            [["tree", "relay", "living_tree", 1, 0, 0, "", ""]],
            [["tree", "relay", "living_tree", 1, 2, 1, 10, 1.1]],
        ]
        for rows in invalid_cases:
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "measurements.csv"
                self.write_measurements(path, rows)
                with self.assertRaises(MeasurementError):
                    calibrate_scenario(
                        SCENARIO,
                        path,
                        condition="living_tree",
                        minimum_reliability=0.9,
                        tick_duration_ms=100,
                    )

    def test_does_not_claim_distances_beyond_a_failed_test(self):
        rows = [
            ["tree", "relay", "living_tree", 1, 10, 5, 100, 0.1],
            ["tree", "relay", "living_tree", 2, 10, 10, 100, 0.1],
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            self.write_measurements(path, rows)

            scenario = calibrate_scenario(
                SCENARIO,
                path,
                condition="living_tree",
                minimum_reliability=0.9,
                tick_duration_ms=100,
            )

        self.assertEqual(scenario["calibration"]["calibrated_edges"], [])
        self.assertIn(
            "no tested distance met",
            scenario["calibration"]["uncalibrated_edges"][0]["reason"],
        )

    def test_rejects_unrepresentable_latency_conversion(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            self.write_measurements(path)
            with self.assertRaisesRegex(MeasurementError, "converted latency"):
                calibrate_scenario(
                    SCENARIO,
                    path,
                    condition="living_tree",
                    minimum_reliability=0.9,
                    tick_duration_ms=1e-320,
                )

    def test_calibration_metadata_is_validated_and_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            self.write_measurements(path)
            calibrated = calibrate_scenario(
                SCENARIO,
                path,
                condition="living_tree",
                minimum_reliability=0.9,
                tick_duration_ms=100,
            )

        report = run_scenario(calibrated)
        self.assertEqual(report["calibration"], calibrated["calibration"])
        self.assertEqual(report["schema_version"], 4)

        invalid = json.loads(json.dumps(calibrated))
        invalid["edges"][0]["loss"] = 0.5
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_scenario(invalid)

    def test_cli_writes_a_new_calibrated_scenario(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario_path = Path(directory) / "scenario.json"
            measurements_path = Path(directory) / "measurements.csv"
            output_path = Path(directory) / "calibrated.json"
            scenario_path.write_text(json.dumps(SCENARIO), encoding="utf-8")
            self.write_measurements(measurements_path)

            result = main([
                "calibrate", str(scenario_path), str(measurements_path),
                "--condition", "living_tree",
                "--minimum-reliability", "0.9",
                "--tick-duration-ms", "100",
                "--output", str(output_path),
            ])

            self.assertEqual(result, 0)
            self.assertEqual(
                json.loads(output_path.read_text(encoding="utf-8"))["version"], 4
            )
            self.assertEqual(
                json.loads(scenario_path.read_text(encoding="utf-8"))["version"], 3
            )


if __name__ == "__main__":
    unittest.main()
