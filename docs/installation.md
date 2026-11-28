# Installation and Linux compatibility

## Supported environment

The application targets Linux systems that provide **Python 3.10 or newer**.
It uses the Python standard library at runtime and makes no distro-specific
system calls, native extensions, or external service connections. This makes
the application distro-agnostic across distributions that meet the Python
requirement; it does not mean every legacy distro ships a supported Python.

Install Python, `venv`, and `pip` using your distribution's normal package
manager. Package names and availability vary by distro. Do not install into a
distribution-managed system Python; use a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

If a distribution does not package Python 3.10+, use a supported isolated
Python installation or run directly from a checkout with a compatible Python:

```sh
PYTHONPATH=src python3 -m mycelial_network
```

## Commands

```sh
mycelial-network --help
mycelial-network validate examples/scenarios/rural-weather.json
mycelial-network run examples/scenarios/rural-weather.json
mycelial-network run examples/scenarios/rural-weather.json --output report.json
mycelial-network demo
mycelial-network desktop
# alternatively:
mycelial-network-desktop
```

The report is JSON on standard output by default. Exit status is zero for a
successful command and non-zero for invalid input or I/O errors. The scenario
runner itself does not connect to a network, write files unless `--output` is
provided, or control external systems.

## Desktop interface

The graphical interface is optional and uses Python's Tkinter. It can open,
validate, and run a scenario; display the resulting JSON report; run the
built-in demo; and save a report chosen by the user. It performs no network,
sensor, or actuator I/O. The CLI remains fully usable without a graphical
session or Tk.

Install Tkinter with your distro's package manager when it is not included in
the Python package:

| Distribution family | Typical package |
| --- | --- |
| Debian / Ubuntu | `python3-tk` |
| Fedora | `python3-tkinter` |
| Alpine | `py3-tkinter` |
| Arch Linux | `tk` |

Package names can vary by release. Start the GUI from an active desktop
session; on a headless machine, use the CLI commands instead.

## Verification

Run the standard-library test suite with `make check`, or:

```sh
python3 -m unittest discover -s tests -v
```

Continuous integration checks Python 3.10–3.15 on Ubuntu and runs source tests
on Ubuntu, Debian, Fedora, and Alpine. It cannot cover every distro release or
every Python build. Tkinter is optional and is not installed by the CI jobs.
The portable source and lack of runtime dependencies are intended to make
distribution packaging straightforward.
