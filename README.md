# Human Mycelial Network

## Tree-adjacent modem research foundation

The intended physical research system has three visible elements: a living
tree beside a modem/gateway, a non-invasive hand dock on the modem, and the
ordinary electronic equipment that bridges their separately testable
interfaces. The modem may later exchange explicitly authorized digital
messages over a conventional network link.

This repository is currently a deterministic-by-seed graph simulator and
research-planning foundation. It is not a proven tree communication system.
It performs no physical sensing or measurement, body-facing I/O, actuator
control, network socket activity, or biological experiment. Physical
feasibility remains unestablished.

The software labels synthetic nodes as `tree_relay` or `human_endpoint`,
links them using scenario-supplied assumptions, and reports graph
connectivity and synthetic endpoint coverage. These roles are labels only:
they represent no real tree, nervous system, person, sensor, modem, or hand
dock. The non-invasive hand dock is the intended physical human-computer
interface for future prototype work. A hand-operated touch surface is not a
neural interface, and no CNS, brain, nerve, muscle, or physiological
connection is implemented or proposed.

Read [the core inspiration and research boundaries](docs/core-inspiration.md)
before interpreting the example or its results.

## Claim status

| Revision 2 question | Repository status |
|---|---|
| Trees hosting or powering sensor nodes | Engineering prior art identified in Revision 2; not reproduced or physically modeled here |
| Tree-related antenna effects | Research hypothesis; not modeled. Measured link trials can be imported without treating them as proof |
| Plant electrical signals and fungal networks | Not modeled; shared environmental drivers and null results matter |
| Touch or capacitive hand dock | Future `simulated` and `bench_tested` interface target; not implemented or tested here |
| Direct bark-to-CNS connection | Unsupported; not modeled or proposed |
| Global organic internet | Not modeled |

## What the simulator models

- Explicitly opted-in graph nodes, with `generic`, `tree_relay`, and
  `human_endpoint` roles. Human endpoints are terminal: they may originate a
  synthetic signal but do not relay received signals.
- Discrete ticks for resource regeneration, repair attempts, and link growth.
- Links with abstract distance limits, latency, probabilistic delivery, and
  signal loss.
- Seeded routing and per-signal counts of eligible and reached synthetic
  human endpoints.
- Versioned JSON scenarios, deterministic JSON reports, and undirected
  GraphML / paired CSV interchange.
- Optional CSV link-trial calibration that records the dataset hash and
  selected experimental condition, and uses only tested distances and
  measured delivery, loss, and latency values.

These are software abstractions. A simulated coverage value is only the
fraction of opted-in endpoint-role nodes reached under the scenario's
assumptions; it says nothing about real people, trees, wireless propagation,
or CNS communication. The simulator also omits interference, concurrent
traffic/congestion, real geographic coordinates, distributed consensus, and
biological processes.

## Quick start

Requires Python 3.10 or newer. Runtime dependencies: none.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
mycelial-network demo
mycelial-network validate examples/scenarios/tree-relay-hypothesis.json
mycelial-network run examples/scenarios/tree-relay-hypothesis.json
```

Run from a source checkout without installation:

```sh
PYTHONPATH=src python -m mycelial_network demo
```

The included scenario is deliberately named a hypothesis: its coordinates,
resources, and link-quality values are illustrative placeholders, not
empirical estimates. See [scenario format](docs/scenario-format.md) for the
role fields and report semantics.

## Interoperability

GraphML supports one undirected graph. The paired CSV format stores node
attributes in one file and edges in another:

```sh
mycelial-network graphml-to-edge-list network.graphml nodes.csv edges.csv
mycelial-network edge-list-to-graphml nodes.csv edges.csv network.graphml
```

The import/export API is also available from `mycelial_network`.

## Repository guide

```text
src/mycelial_network/   simulator, scenario validation, CLI, interchange
examples/               abstract scenarios and API examples
docs/                   inspiration, limitations, format, and safety notes
tests/                  unit, integration, malformed-input, and scale checks
attic/                  shelved Tk desktop interface (not packaged or supported)
```

Scenario schema version 5 adds optional, auditable observation records.
It continues to accept version 3 scenarios and version 4 calibration
scenarios; versions 1 and 2 are rejected. See the
[measurement workflow](docs/measurement-workflow.md) for controlled
comparisons, the CSV format, and calibration semantics. A blank
[link-measurement template](examples/link-measurements-template.csv) is
provided; it contains no fabricated measurements.

See [the physical system concept](docs/physical-system-concept.md) and
[the staged prototype roadmap](docs/physical-prototype-roadmap.md) for the
non-damaging, non-invasive research direction.

Development guidance is in [CONTRIBUTING.md](CONTRIBUTING.md).

## License

GNU GPL-3.0-or-later. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
