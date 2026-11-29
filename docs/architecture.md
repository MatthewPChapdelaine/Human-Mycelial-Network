# Architecture and limits

## What is modeled

The package is an in-memory, undirected graph simulator. Nodes have a role
(`generic`, `tree_relay`, or `human_endpoint`), abstract 2D coordinates,
explicit opt-in, and a bounded resource value. The role is a label, not a
model of a tree, human, CNS, or device. Links have a distance limit, optional
consent gate, reliability, signal loss, integer latency, and a broken/working
state.

Each `advance_tick()` increments the clock, regenerates node resources up to
their capacity, then attempts to repair broken links in stable endpoint order.
Repair requires the link's endpoints to remain opted in when consent is
required, remain within range, and have enough resource. `grow()` uses a
spatial hash to find nearby opted-in pairs; connecting a pair consumes a
configured amount of resource at each endpoint. `remove_edge()` deletes a
link, while `break_edge()` marks it repairable.

Signal routing considers active links. Each link traversal has a seeded
reliability/drop draw, contributes its latency to arrival time, and applies
per-tick decay and configured link loss to signal strength. Routing is bounded
by maximum hops and elapsed ticks. An opted-out node cannot originate or
receive signals. A `human_endpoint` can originate a synthetic signal but does
not forward signals it receives. Seeded randomness and stable iteration make
a scenario repeatable.

The scenario runner advances the configured number of ticks (maintenance and
growth each tick), then routes the listed signals over the final graph.
Reports include final connectivity, node role counts, resource values,
repairs, growth events, and signal delivery tick/hop/strength values. For each
signal, synthetic endpoint coverage is the number of reached, opted-in
`human_endpoint` nodes divided by all opted-in `human_endpoint` nodes. This is
graph reachability only, not a measurement of human or neural communication.

## Layers and deliberate limitations

| Layer | Prototype representation | Not modeled |
| --- | --- | --- |
| Node | Identity string, role label, planar coordinates, opt-in, bounded resource | Real tree/human/device, CNS activity, verified identity, real location, consent workflow |
| Link | Distance, consent gate, reliability, loss, latency, repair state | Cryptography, transport, availability guarantees, interference, congestion |
| Signal | Opaque string payload, strength, arrival tick, hop count | Protocol framing, encryption, delivery guarantees, concurrent traffic |
| Local decision | `resolve_proposal` over an explicit eligible set | Distributed consensus, Byzantine tolerance, proposal lifecycle, governance |
| Interchange | Undirected GraphML and paired node/edge CSV | CRS metadata, directed graphs, topology-specific extensions |

Coordinates, resources, and link values are scenario-supplied. Link values
may be assumptions or be imported from a repeated-trial CSV. Calibration
selects observed values at the furthest consecutive tested distance meeting a
user-supplied threshold, and stores the source hash and condition in schema 5
scenario metadata. It does not authenticate source data or validate an
experiment. Reliability draws still model independent delivery/drop outcomes
based on the configured empirical fraction. The simulator does not model
biology, power, radio propagation, a physical mesh, sensors, actuators, CNS
connections, weather, real-time scheduling, concurrent signals, or human
behavior. Simulated opt-in is not a consent mechanism.

## Use and extension

Run `PYTHONPATH=src python -m mycelial_network demo` for a built-in scenario or
`PYTHONPATH=src python examples/civic_sensor_mesh.py` for an API example.
The project's hypothesis and safety boundary are described in
[core-inspiration.md](core-inspiration.md). The measured-data boundary and
workflow are documented in [measurement-workflow.md](measurement-workflow.md).
Scenario and interchange formats are documented in
[scenario-format.md](scenario-format.md).

Before any real-world integration, define threat boundaries, failure
behavior, data retention, authorization, participant exit, and independent
safety review. This package is not production infrastructure.
