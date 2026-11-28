import unittest

from mycelial_network import NetworkNode, NetworkSimulation, Signal


class NetworkSimulationTests(unittest.TestCase):
    def setUp(self):
        self.network = NetworkSimulation(seed=3)
        self.network.add_node(NetworkNode("a", 0, 0))
        self.network.add_node(NetworkNode("b", 1, 0))
        self.network.add_node(NetworkNode("c", 2, 0))

    def test_growth_spends_resources_and_is_reproducible(self):
        created = self.network.grow(radius=1.1, resource_cost=0.2)
        self.assertEqual(len(created), 2)
        self.assertAlmostEqual(self.network.nodes["a"].resource, 0.8)
        self.assertAlmostEqual(self.network.nodes["b"].resource, 0.6)
        self.assertAlmostEqual(self.network.nodes["c"].resource, 0.8)

    def test_non_opted_in_node_does_not_grow_or_receive_signal(self):
        self.network.nodes["b"].opted_in = False
        self.network.connect("a", "b", max_distance=2)
        self.network.connect("b", "c", max_distance=2)
        self.assertEqual(self.network.active_edges(), [])
        deliveries = self.network.propagate(Signal("s", "a", "notice"))
        self.assertEqual([item.node_id for item in deliveries], ["a"])

    def test_signal_is_attenuated_and_stops_after_max_hops(self):
        self.network.connect("a", "b", max_distance=1.1)
        self.network.connect("b", "c", max_distance=1.1)
        deliveries = self.network.propagate(
            Signal("s", "a", "notice"), decay=0.25, max_hops=1
        )
        self.assertEqual([item.node_id for item in deliveries], ["a", "b"])
        self.assertAlmostEqual(deliveries[1].strength, 0.75)

    def test_growth_respects_resource_limits(self):
        for node in self.network.nodes.values():
            node.resource = 0.05
        self.assertEqual(
            self.network.grow(radius=1.1, resource_cost=0.1), []
        )

    def test_unknown_node_is_reported(self):
        with self.assertRaisesRegex(ValueError, "unknown node"):
            self.network.connect("a", "missing", max_distance=1)

    def test_nodes_reject_non_finite_coordinates(self):
        with self.assertRaisesRegex(ValueError, "must be finite"):
            NetworkNode("invalid", float("nan"), 0)


if __name__ == "__main__":
    unittest.main()
