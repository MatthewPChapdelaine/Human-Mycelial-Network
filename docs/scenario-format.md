# Scenario JSON format

Scenario files use UTF-8 JSON with a required integer `version` field. The
current schema is version `1`. Unknown fields are rejected so misspelled
settings cannot silently take effect. Optional settings use the defaults
listed below.

```json
{
  "version": 1,
  "seed": 12,
  "nodes": [
    {"id": "hub", "x": 0, "y": 0, "resource": 1.0, "opted_in": true},
    {"id": "station", "x": 1, "y": 0, "resource": 1.0, "opted_in": true}
  ],
  "edges": [
    {"source": "hub", "target": "station", "max_distance": 2.0}
  ],
  "growth": {"radius": 1.0, "resource_cost": 0.1},
  "propagation": {"decay": 0.2, "min_strength": 0.05, "max_hops": 10},
  "signals": [
    {"id": "notice", "origin": "hub", "payload": "simulated message"}
  ],
  "proposals": [
    {
      "id": "local-choice",
      "eligible_nodes": ["hub", "station"],
      "votes": {"hub": true, "station": false},
      "quorum": 0.5
    }
  ]
}
```

## Fields

- `seed` is an optional integer (default `0`) used to reproduce link ordering.
- `nodes` is required. Every node has a unique non-empty `id`, finite numeric
  `x` and `y`, optional non-negative `resource` (default `1.0`), and optional
  `opted_in` boolean (default `true`).
- `edges` optionally defines initial links. Endpoints must name distinct,
  existing nodes. `max_distance` is non-negative. `consent_required` defaults
  to `true`; opt-out still deactivates those edges.
- `growth` defaults to radius `1.0`, resource cost `0.1` per endpoint, and no
  new-edge limit. `max_new_edges` can cap links added during this run.
- `propagation` defaults to decay `0.2`, minimum strength `0.05`, and ten hops.
- `signals` and `proposals` default to empty arrays. Signal strengths and
  decay are in `[0, 1]`; proposal quorum is in `(0, 1]`. Votes from nodes not
  listed as eligible are ignored by the local voting model.

The runner returns a versioned JSON report containing active connectivity,
growth, signal delivery strengths and hop counts, and proposal results.
Coordinates, resources, votes, and payloads are simulation data only. Do not
put real participant information, secrets, or operational alerts in scenario
files.
