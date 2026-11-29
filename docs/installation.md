# Installation

## Requirements

Python 3.10 or newer. Runtime code uses only the standard library and does not
require Tkinter, native extensions, or external services.

Use an isolated environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

Or run from a source checkout without installation:

```sh
PYTHONPATH=src python3 -m mycelial_network
```

## Commands

```sh
mycelial-network --help
mycelial-network demo
mycelial-network validate examples/scenarios/rural-weather.json
mycelial-network validate examples/scenarios/tree-relay-hypothesis.json
mycelial-network run examples/scenarios/rural-weather.json --output report.json
mycelial-network graphml-to-edge-list network.graphml nodes.csv edges.csv
mycelial-network edge-list-to-graphml nodes.csv edges.csv network.graphml
```

Reports are JSON on standard output by default. Exit status is zero on
success and non-zero for invalid input or I/O errors. The scenario runner
does not write files unless an output path is supplied and performs no
network, sensor, or actuator I/O.

The former Tk desktop interface is shelved in [`attic/desktop.py`](../attic/desktop.py).
It is not packaged, supported, or included in CI. The CLI and Python API are
the supported interfaces.

## Verification

Run the standard-library tests with:

```sh
make check
```

CI checks the Python version matrix and source execution on Ubuntu, Debian,
Fedora, and Alpine. These smoke tests do not imply support for every release
or package configuration of those distributions.
