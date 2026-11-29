"""Illustrative rural sensor-mesh scenario; does not access real sensors."""

from mycelial_network import NetworkNode, NetworkSimulation, Signal, resolve_proposal


def main() -> None:
    network = NetworkSimulation(seed=24)
    places = [
        ("town-hall", 0, 0),
        ("clinic", 1, 0),
        ("library", 1, 1),
        ("weather-post", 2, 1),
        ("farm-coop", 3, 1),
        ("private-home", 2, 2),
    ]
    for node_id, x, y in places:
        network.add_node(
            NetworkNode(
                node_id, x, y, resource=0.7,
                opted_in=node_id != "private-home",
            )
        )

    network.advance_tick()
    network.grow(radius=1.5, resource_cost=0.1)
    result = network.propagate(
        Signal("frost-watch", "weather-post", "simulated frost threshold"),
        decay=0.12,
        min_strength=0.2,
    )
    print("Simulated frost notice reaches:")
    for delivery in result:
        print(f"- {delivery.node_id} (tick {delivery.tick}, hop {delivery.hops})")

    decision = resolve_proposal(
        "share-aggregate-weather",
        {
            "town-hall": True,
            "clinic": True,
            "library": True,
            "weather-post": False,
            "unknown-device": True,
        },
        eligible_nodes={"town-hall", "clinic", "library", "weather-post", "farm-coop"},
        quorum=0.6,
    )
    print(
        "Local proposal:",
        "accepted" if decision.accepted else "not accepted",
        f"({decision.participating_nodes} participants; quorum={decision.quorum_met})",
    )


if __name__ == "__main__":
    main()
