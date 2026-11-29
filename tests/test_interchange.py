import tempfile
import unittest
from pathlib import Path

from mycelial_network import (
    InterchangeError,
    NetworkNode,
    NetworkSimulation,
    load_edge_list,
    load_graphml,
    write_edge_list,
    write_graphml,
)
from mycelial_network.cli import main


class InterchangeTests(unittest.TestCase):
    def setUp(self):
        self.network = NetworkSimulation(seed=9)
        self.network.add_node(NetworkNode(
            "a&b", 0.25, 1.5, resource=0.4, opted_in=True,
            resource_capacity=0.8, regeneration_rate=0.03,
            role="tree_relay",
        ))
        self.network.add_node(NetworkNode(
            "c", 1, 2, resource=0.5, opted_in=False,
            role="human_endpoint",
        ))
        self.network.connect(
            "a&b", "c", max_distance=4, consent_required=False,
            reliability=0.7, loss=0.15, latency=3,
        )
        self.network.break_edge("a&b", "c")

    def assert_network_equal(self, actual):
        self.assertEqual(actual.nodes, self.network.nodes)
        self.assertEqual(actual.edges, self.network.edges)

    def test_graphml_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "network.graphml"
            write_graphml(self.network, path)
            self.assert_network_equal(load_graphml(path))

    def test_csv_edge_list_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            nodes = Path(directory) / "nodes.csv"
            edges = Path(directory) / "edges.csv"
            write_edge_list(self.network, nodes, edges)
            self.assert_network_equal(load_edge_list(nodes, edges))

    def test_directed_graphml_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "directed.graphml"
            path.write_text(
                '<graphml><graph edgedefault="directed"/></graphml>',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(InterchangeError, "directed"):
                load_graphml(path)

    def test_cli_converts_between_graphml_and_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            graphml = Path(directory) / "network.graphml"
            nodes = Path(directory) / "nodes.csv"
            edges = Path(directory) / "edges.csv"
            converted = Path(directory) / "converted.graphml"
            write_graphml(self.network, graphml)

            self.assertEqual(main([
                "graphml-to-edge-list", str(graphml), str(nodes), str(edges)
            ]), 0)
            self.assertEqual(main([
                "edge-list-to-graphml", str(nodes), str(edges), str(converted)
            ]), 0)
            self.assert_network_equal(load_graphml(converted))


if __name__ == "__main__":
    unittest.main()
