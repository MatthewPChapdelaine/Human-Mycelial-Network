# Architecture overview

## What this prototype models

The package models a graph whose nodes have coordinates, a finite abstract resource budget, and an opt-in flag. Edges connect pairs of nodes and are usable only when both endpoints remain opted in and within the edge's distance limit. Growth considers nearby opted-in pairs, consumes a configurable amount of resource at each endpoint, and uses an explicit seed to make candidate ordering reproducible.

Signals propagate breadth-first over active links. Each hop attenuates signal strength; a minimum strength and maximum hop count bound propagation. The simulator is in-memory and performs no network, filesystem, sensor, or actuator I/O.

## Layers

| Layer | Prototype representation | Deliberate limitation |
| --- | --- | --- |
| Node | `NetworkNode` identity, position, resource, opt-in | No identity verification, real location, or human consent workflow |
| Edge | `Edge` distance boundary and consent requirement | No cryptography, transport, availability guarantees, or trust negotiation |
| Signal | `Signal` with opaque string payload and bounded strength | No encryption, routing protocol, delivery guarantee, or payload validation |
| Local decision | `resolve_proposal` over an explicit eligible set | Simple voting only; not distributed consensus, Byzantine tolerance, or governance |

Coordinates and resource values are abstract. The model does not simulate fungal growth, biological sensing, power use, or a physical mesh.

## Run and extend

Run `PYTHONPATH=src python -m mycelial_network` for a small demo, or `PYTHONPATH=src python examples/civic_sensor_mesh.py` for an illustrative scenario. The package uses only the Python standard library. Add scenarios as data and tests before introducing external integrations.

Before any real-world integration, define threat boundaries, failure behavior, data retention, authorization, participant exit, and independent safety review. The in-memory opt-in boolean is not a deployment-ready consent mechanism.
