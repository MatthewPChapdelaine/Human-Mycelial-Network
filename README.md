# Mycelial Network with Organic Servers

**Humans should have a Mycelial Network with Organic Servers.**

This repository explores the vision, architecture, and early prototypes for a decentralized, resilient infrastructure that treats human settlements, living systems, and computation as nodes on the same continuous mesh—modeled on the underground fungal networks that already connect forests.

The software in this repository is an **abstract, deterministic-by-seed simulation** of selected network ideas. It does not control hardware, model real fungal physiology, or provide wet-lab instructions. The “mycelial” terminology describes network behavior, not an assertion that biological systems can safely or reliably provide infrastructure.

## Vision

In nature, mycelium is a living, self-repairing, peer-to-peer substrate. It moves nutrients, chemical signals, and warnings between trees with extreme efficiency and redundancy. The “servers” *are* the network.

A human mycelial network applies the same principles:

- **Decentralized and geographically grounded** rather than always-on global client-server.
- **Organic servers** (fungal substrates, engineered biofilms, DNA storage, hybrid bio-electronics) co-located with high-speed silicon where needed.
- **Consent-based edges** that activate only under shared proximity and chemical/electrical state.
- **Self-repair and resource allocation** via biological mechanisms (quorum sensing, gradients, redundancy).
- **Optional human interfaces** ranging from environmental cues to thin bio-electronic layers—no forced presence.

This is Industry 5.0 thinking: infrastructure that stops fighting biology and starts behaving like it. It prioritizes rural resilience, long-term archival, living-system sensing, and energy that scales with actual demand.

## Research context

The README’s original research bullets are hypotheses and literature leads, not verified product capabilities or design requirements. Before using a scientific result to guide an implementation, record its primary source, methods, replication status, and limitations in [the research notes](docs/research-notes.md). No biological material or wet-lab work is required by this project.

## Repository structure

```
src/mycelial_network/         Python package, simulator, CLI, desktop app
examples/                     Scripts and versioned example scenarios
docs/                         Architecture, format, Linux, research, and safety
tests/                        Standard-library unit and integration tests
.github/workflows/            Linux/Python continuous integration
```

## Quick start

Requires Python 3.10 or newer. Runtime dependencies: none. On any Linux
distribution with a supported Python, install in a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
mycelial-network --help
mycelial-network demo
```

The CLI works in headless environments. To open the desktop interface, install
your distro's optional Tkinter package and run:

```sh
mycelial-network desktop
# or
mycelial-network-desktop
```

Run a scenario, validate it without execution, or write a JSON report:

```sh
mycelial-network validate examples/scenarios/rural-weather.json
mycelial-network run examples/scenarios/rural-weather.json --output report.json
```

The simulator supports opt-in nodes, proximity-limited edges, resource-limited
growth, attenuating signals, local voting, and deterministic JSON reports. For
installation details see [Linux compatibility](docs/installation.md), [scenario
format](docs/scenario-format.md), and the [architecture overview](docs/architecture.md).
The package can also be run from a source checkout with
`PYTHONPATH=src python3 -m mycelial_network`.

The project is distro-agnostic, not distro-independent of Python: older Linux
releases without Python 3.10+ need a separate supported Python installation.
CI checks Python 3.10–3.15 on Ubuntu and smoke-tests Ubuntu, Debian, Fedora,
and Alpine; it cannot claim to have tested every distribution release.

## Scope and safety

This is a research and civic-design prototype, not a production network or a biological-computing toolkit. Simulated consent is a software flag and does not replace meaningful human consent, privacy review, accessibility work, or legal authorization. Do not connect this prototype to real sensors, actuators, personal data, or biological systems without a separate threat model, safety review, and explicit authorization.

## Roadmap

- [x] Abstract simulation of network growth and signal propagation
- [x] Document node, edge, and bounded local-voting layers
- [x] Non-deployable civic sensor-mesh scenario
- [x] Initial consent, privacy, and safety principles
- [x] Installable CLI, versioned JSON input, and machine-readable reports
- [x] Distro-agnostic Linux package with no runtime dependencies
- [ ] Validate research claims against primary sources and record limitations
- [ ] Review the civic pilot concept with affected community members

## Development

Run the standard-library tests and compile check with `make check`. Contribution
guidance is in [CONTRIBUTING.md](CONTRIBUTING.md); security scope and reporting
are described in [SECURITY.md](SECURITY.md).

## License

GNU GPL-3.0-or-later — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Contributing

Ideas, simulations, literature reviews, and careful experimental protocols are welcome. This is a long-horizon concept; rigor and safety matter.

---

*Inspired by the wood-wide web and the emerging field of fungal and organic computing.*
