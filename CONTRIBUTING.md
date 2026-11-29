# Contributing

Contributions to the simulator, documentation, examples, and carefully
qualified research summaries are welcome.

## Development setup

Python 3.10 or newer is required. Runtime code uses only the Python standard
library. The shelved Tk desktop interface in `attic/` is not part of the
supported package.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
make check
```

For source-tree work without installing the package, run:

```sh
make check
PYTHONPATH=src python -m mycelial_network demo
```

## Change expectations

- Add or update focused tests for behavior changes.
- Keep scenario and report schema changes versioned and documented.
- Keep scenarios reproducible and free of private or real sensor data.
- Exercise malformed inputs and representative scale when changing loaders or
  graph algorithms.
- Do not add biological procedures, hardware control, telemetry, or network
  access without a separately reviewed proposal and safety analysis.
- Preserve the distinction between abstract graph roles, ordinary hand-touch
  input, tree-side measurement, and conventional network transport.
- Keep runtime dependencies at zero unless a concrete need is documented.
