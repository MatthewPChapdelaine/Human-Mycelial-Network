"""Minimal API example; all nodes, links, and messages are simulated."""

from mycelial_network import NetworkNode, NetworkSimulation, Signal


def main() -> None:
    network = NetworkSimulation(seed=12)
    network.add_node(NetworkNode(
        "community-hub", 0, 0, resource=0.5, opted_in=True
    ))
    network.add_node(NetworkNode(
        "weather-station", 0.8, 0.2, resource=0.5, opted_in=True
    ))
    network.grow(radius=1, resource_cost=0.05)

    for delivery in network.propagate(
        Signal("weather-demo", "weather-station", "rainfall threshold"),
        decay=0.1,
    ):
        print(
            f"{delivery.node_id}: tick={delivery.tick}, hop={delivery.hops}, "
            f"strength={delivery.strength:.2f}"
        )


if __name__ == "__main__":
    main()
