# Human Mycelial Network

This repository contains a small, deterministic-by-seed Python simulator for
an abstract, consent-gated network graph. Nodes have 2D coordinates and bounded
resources; links can have latency, packet-delivery reliability, and signal
loss; simulation ticks regenerate resources, attempt repairs, and add nearby
links. Signals route over active links and reports are JSON.

The project is a graph simulation, not biological computing, a networking
stack, a civic alert system, or a model of real fungal physiology. Coordinates,
resources, consent, link quality, and signal payloads are synthetic inputs.
No real network, sensor, actuator, or biological system is contacted. Local
files are read or written only through explicit scenario and interchange API
or CLI calls.

## What the simulator does

- Requires explicit node opt-in (`opted_in` defaults to `false`); opt-out
  disables consent-gated links and prevents a node from receiving or
  originating signals.
- Uses seeded randomness for candidate link selection and probabilistic link
  delivery, so a scenario and seed produce repeatable reports.
- Advances discrete ticks. Resources regenerate up to capacity, broken links
  can be repaired when both endpoints consent and can pay the repair cost, and
  growth spends resources to connect nearby opted-in nodes.
- Routes signals over undirected links. Latency is measured in ticks; edge
  reliability models delivery/drop, while edge loss and configured decay
  reduce signal strength.
- Reads versioned JSON scenarios, writes deterministic JSON reports, and
  imports/exports GraphML or paired CSV node/edge lists.

This remains a compact research prototype. It does not model concurrent
traffic or congestion, interference, real geographic distance, identity,
cryptographic security, distributed consensus, or biological processes.
`resolve_proposal` is bounded local voting only. Simulated opt-in is not
meaningful human consent, and reports are not suitable for real emergency or
infrastructure decisions. See [the architecture and limitations](docs/architecture.md)
and [safety notes](docs/ethics-and-safety.md).

## Quick start

Requires Python 3.10 or newer. Runtime dependencies: none.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
mycelial-network demo
mycelial-network validate examples/scenarios/rural-weather.json
mycelial-network run examples/scenarios/rural-weather.json --output report.json
```

Run from a source checkout without installation:

```sh
PYTHONPATH=src python -m mycelial_network demo
```

## Interoperability

GraphML supports one undirected graph. The paired CSV format stores node
attributes in one file and edges in another:

```sh
mycelial-network graphml-to-edge-list network.graphml nodes.csv edges.csv
mycelial-network edge-list-to-graphml nodes.csv edges.csv network.graphml
```

The import/export API is also available from `mycelial_network`. Supported
attributes and schema rules are documented in [scenario and interchange
formats](docs/scenario-format.md).

## Repository guide

```text
src/mycelial_network/   simulator, scenario validation, CLI, interchange
examples/               examples and schema-v2 JSON scenarios
docs/                   architecture, installation, format, and safety notes
tests/                  standard-library unit, integration, and scale checks
attic/                  shelved Tk desktop interface (not packaged or supported)
```

The JSON scenario schema is version 2. Version 1 files are rejected explicitly;
add `version: 2` and opt in participating nodes explicitly when migrating.
See [installation and usage](docs/installation.md),
[scenario format](docs/scenario-format.md), and
[development guidance](CONTRIBUTING.md).

## License

GNU GPL-3.0-or-later. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
