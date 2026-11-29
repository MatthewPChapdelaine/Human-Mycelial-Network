import unittest
from unittest.mock import patch

from mycelial_network import NetworkNode, NetworkSimulation, Signal


class NetworkSimulationTests(unittest.TestCase):
    def setUp(self):
        self.network = NetworkSimulation(seed=3)
        self.network.add_node(NetworkNode("a", 0, 0, opted_in=True))
        self.network.add_node(NetworkNode("b", 1, 0, opted_in=True))
        self.network.add_node(NetworkNode("c", 2, 0, opted_in=True))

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
        self.assertEqual(deliveries[1].tick, 1)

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

    def test_opted_out_origin_does_not_broadcast(self):
        self.network.nodes["a"].opted_in = False
        self.network.connect("a", "b", max_distance=2)
        self.assertEqual(
            self.network.propagate(Signal("s", "a", "notice")), []
        )

    def test_opted_out_receiver_is_blocked_even_on_ungated_edge(self):
        self.network.nodes["b"].opted_in = False
        self.network.connect(
            "a", "b", max_distance=2, consent_required=False
        )
        deliveries = self.network.propagate(Signal("s", "a", "notice"))
        self.assertEqual([item.node_id for item in deliveries], ["a"])

    def test_human_endpoint_does_not_forward_received_signals(self):
        network = NetworkSimulation(seed=0)
        network.add_node(NetworkNode(
            "tree-a", 0, 0, opted_in=True, role="tree_relay"
        ))
        network.add_node(NetworkNode(
            "endpoint", 1, 0, opted_in=True, role="human_endpoint"
        ))
        network.add_node(NetworkNode(
            "tree-b", 2, 0, opted_in=True, role="tree_relay"
        ))
        network.connect("tree-a", "endpoint", max_distance=2)
        network.connect("endpoint", "tree-b", max_distance=2)

        deliveries = network.propagate(Signal("s", "tree-a", "synthetic"))
        self.assertEqual(
            [delivery.node_id for delivery in deliveries], ["tree-a", "endpoint"]
        )

    def test_tick_regenerates_resources_and_repairs_broken_links(self):
        edge = self.network.connect("a", "b", max_distance=2)
        self.network.nodes["a"].resource = 0.0
        self.network.nodes["b"].resource = 0.0
        self.network.break_edge("a", "b")
        self.assertEqual(self.network.active_edges(), [])

        self.network.advance_tick(repair_cost=0.1)
        self.assertEqual(self.network.active_edges(), [edge])
        self.assertAlmostEqual(self.network.nodes["a"].resource, 0.0)
        self.assertAlmostEqual(self.network.nodes["b"].resource, 0.0)

    def test_link_reliability_latency_and_loss_affect_delivery(self):
        self.network.connect(
            "a", "b", max_distance=2, reliability=1.0, latency=3, loss=0.2
        )
        delivery = self.network.propagate(
            Signal("s", "a", "notice"), decay=0.1, max_ticks=2
        )
        self.assertEqual([item.node_id for item in delivery], ["a"])

        delivery = self.network.propagate(
            Signal("s", "a", "notice"), decay=0.1, max_ticks=3
        )
        self.assertEqual(delivery[1].tick, 3)
        self.assertAlmostEqual(delivery[1].strength, 0.8 * 0.9**3)

    def test_weaker_early_path_still_forwards_when_stronger_path_is_late(self):
        self.network.add_node(NetworkNode("d", 3, 0, opted_in=True))
        self.network.connect("a", "b", max_distance=4, latency=3)
        self.network.connect("a", "c", max_distance=4, loss=0.5)
        self.network.connect("c", "b", max_distance=4)
        self.network.connect("b", "d", max_distance=4)

        deliveries = self.network.propagate(
            Signal("s", "a", "notice"), decay=0, max_ticks=3
        )
        by_node = {item.node_id: item for item in deliveries}
        self.assertIn("d", by_node)
        self.assertEqual(by_node["d"].tick, 3)
        self.assertAlmostEqual(by_node["d"].strength, 0.5)

    def test_remove_edge_deletes_link(self):
        self.network.connect("a", "b", max_distance=2)
        self.network.remove_edge("a", "b")
        self.assertEqual(self.network.edges, {})

    def test_growth_spatial_index_finds_nearby_pairs(self):
        network = NetworkSimulation(seed=0)
        for index in range(1000):
            network.add_node(NetworkNode(
                f"n{index}", float(index * 10), 0, opted_in=True
            ))
        network.add_node(NetworkNode("near", 0.5, 0, opted_in=True))
        original_distance = NetworkNode.distance_to
        with patch.object(
            NetworkNode, "distance_to", autospec=True,
            side_effect=original_distance,
        ) as distance_to:
            created = network.grow(radius=1)
        self.assertEqual(
            [(edge.source, edge.target) for edge in created], [("n0", "near")]
        )
        self.assertLess(distance_to.call_count, 10)

    def test_spatial_index_checks_adjacent_negative_coordinate_cells(self):
        network = NetworkSimulation(seed=0)
        network.add_node(NetworkNode("west", -0.5, 0, opted_in=True))
        network.add_node(NetworkNode("east", 0.5, 0, opted_in=True))
        created = network.grow(radius=1)
        self.assertEqual(
            [(edge.source, edge.target) for edge in created],
            [("east", "west")],
        )


if __name__ == "__main__":
    unittest.main()
