# Scenario and interchange formats

## JSON scenarios

Scenario files use UTF-8 JSON with a required integer `version`. The current
schema version is `5`; versions 3 and 4 remain supported. Versions 1 and 2
are rejected so node roles and their report semantics cannot be mistaken for
older schemas. Unknown keys are rejected.

```json
{
  "version": 5,
  "seed": 12,
  "simulation": {"ticks": 3, "repair_cost": 0.1},
  "nodes": [
    {
      "id": "hub", "x": 0, "y": 0, "resource": 0.8,
      "resource_capacity": 1.0, "regeneration_rate": 0.1,
      "opted_in": true, "role": "tree_relay"
    },
    {
      "id": "station", "x": 1, "y": 0, "opted_in": true,
      "role": "human_endpoint"
    }
  ],
  "edges": [
    {
      "source": "hub", "target": "station", "max_distance": 2.0,
      "reliability": 0.95, "loss": 0.05, "latency": 2
    }
  ],
  "growth": {
    "radius": 1.0, "resource_cost": 0.1, "reliability": 1.0,
    "loss": 0.0, "latency": 1
  },
  "propagation": {
    "decay": 0.1, "min_strength": 0.05, "max_hops": 10, "max_ticks": 10
  },
  "signals": [{"id": "notice", "origin": "hub", "payload": "simulated"}],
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

### Fields

- `seed` is an optional integer (default `0`) for reproducible growth and
  packet-delivery outcomes.
- `nodes` is required. Each node has a unique non-empty `id`, finite `x` and
  `y`, optional non-negative `resource` (default `1.0`), optional
  `resource_capacity` (default `1.0`, at least its initial resource),
  non-negative `regeneration_rate` (default `0.1`), and `opted_in` (default
  `false`). `role` defaults to `generic` and accepts `generic`, `tree_relay`,
  or `human_endpoint`. These are labels for abstract graph vertices, not
  representations of trees, people, bodies, or devices. Opt-in must be
  explicit to participate in consent-gated links or send/receive signals.
  Human endpoints can originate their own synthetic signal but do not relay
  signals they receive.
- `edges` is optional. Endpoints must name distinct existing nodes.
  `max_distance` is non-negative; `consent_required` defaults to `true`.
  `reliability` and `loss` are in `[0, 1]` and default to `1.0` and `0.0`.
  `latency` is a positive integer number of ticks (default `1`), and `broken`
  defaults to `false` for a link that can be repaired on a later tick.
- `simulation` defaults to one tick and repair cost `0.1`. Each tick
  regenerates resources, attempts repairs, then grows links. Repair cost is
  charged at each endpoint.
- `growth` defaults to radius `1.0`, cost `0.1` per endpoint, no edge limit,
  reliability `1.0`, loss `0.0`, and latency `1`. `max_new_edges` can cap each
  tick's growth.
- `propagation` defaults to decay `0.2`, minimum strength `0.05`, ten hops,
  and ten elapsed ticks. Signal strength decays each tick of link latency and
  by each traversed edge's `loss`.
- `signals` and `proposals` default to empty arrays. Signal payloads are
  opaque strings. Proposals use bounded local voting only; votes from
  ineligible nodes are ignored.

The report uses schema version 5. Signal deliveries include `tick`, `hops`,
and `strength`; node role counts, resources, tick counts, repairs, and
per-tick growth are also reported. For each signal,
`synthetic_human_endpoint_coverage` is the fraction of opted-in
`human_endpoint` nodes reached in the graph. The metric describes only this
scenario's assumptions; it is not evidence of human or CNS communication.
When no opted-in human endpoints exist, coverage is `0.0`. Do not put personal
information, secrets, or operational alerts in scenario files.

### Measurement calibration

The `calibrate` command imports repeated link-trial observations into a new
scenario. It writes version 5 and adds a `calibration` object containing the
input CSV's SHA-256, the selected experimental condition, the reliability
threshold, the simulation tick duration, calibrated-edge summaries, and any
edges left uncalibrated. The report produced by `run` carries that provenance
forward. The hash identifies the exact input file; it does not verify its
source, quality, or scientific validity.

```sh
mycelial-network calibrate scenario.json measurements.csv \
  --condition living_tree \
  --minimum-reliability 0.95 \
  --tick-duration-ms 1000 \
  --output calibrated-scenario.json
mycelial-network run calibrated-scenario.json
```

The CSV header must be exactly:

```text
source,target,condition,distance_m,attempts,successes,latency_ms,loss_fraction
```

Each row summarizes repeated trials for one endpoint pair, condition, and
tested separation. `latency_ms` is the mean latency of successful deliveries;
`loss_fraction` is a separately measured, normalized signal-strength loss,
not packet-drop rate. Both fields must be blank when there were no successes.
If multiple rows share a distance, attempts and successes are pooled and the
two per-success metrics are weighted by successful deliveries.

For each measured scenario edge, calibration selects the furthest consecutive
tested distance whose empirical delivery fraction meets the threshold. It
uses only metrics observed at that distance; a failed closer test stops the
search, and no link metrics or tested distances are interpolated or
extrapolated. The selected distance, delivery fraction, loss, and latency are
copied into `max_distance`,
`reliability`, `loss`, and `latency`. Latency is rounded up to whole
simulation ticks using the explicitly supplied tick duration. Edges without a
qualifying measurement remain unchanged and are listed as uncalibrated in the
scenario metadata; they must not be interpreted as measured.

The graph still assumes all separations up to `max_distance` are reachable and
uses a fixed link profile throughout that range. Those in-range separations
are not individually established by the imported measurements. The simulator
does not model changing weather, interference, antenna physics, or
distance-dependent signal quality. Use scenario coordinates in meters when
comparing active-edge distances with calibrated meter values. Keep the
original CSV with the output scenario so reviewers can inspect the hashed
source data. Do not include personal or precise location data.

## Evidence observations

Schema version 5 optionally accepts an `observations` array. Each record is
offline metadata, not a measurement or hardware driver. Required fields are:

- `observation_id`: non-identifying unique identifier
- `source_component`: `living_tree`, `tree_side_front_end`,
  `modem_gateway`, `hand_dock`, `conventional_network`, or `integrated_path`
- `measurement_category`: plain-language name for what was measured
- `evidence_status`: `concept`, `hypothesis`, `simulated`, `bench_tested`,
  `field_observed`, or `independently_replicated`
- `timestamp`: timestamp text
- `timestamp_basis`: `UTC` or a clearly stated relative-time basis
- `units`: unit or `unitless`
- `measurement_definition`: exact measured quantity or operation
- `instrument_id`: non-identifying instrument name or identifier
- `calibration_status`: calibration state
- `experimental_condition`: declared active condition

Optional fields include `control_condition`, `attempts`, `successes`,
`environmental_covariates`, `uncertainty`, `limitations`, and `source_hash`.
The source hash is a SHA-256 traceability value, not proof of authenticity.
Unknown keys are rejected. Scenarios must not contain personal information,
raw biometric data, precise coordinates, secrets, or fabricated field values.
Synthetic examples must use `evidence_status: "simulated"` and, where useful,
include an explicit null or failed result.

## GraphML

The CLI imports/exports one **undirected** GraphML graph. Node data keys are
`x`, `y`, `resource`, `opted_in`, `resource_capacity`, `regeneration_rate`,
and `role`.
Edge keys are `max_distance`, `consent_required`, `reliability`, `loss`,
`latency`, and `broken`. Missing attributes use these defaults: nodes use
`x=0`, `y=0`, `resource=1`, `opted_in=false`, `resource_capacity=1`, and
`regeneration_rate=0.1`, `role=generic`; edges use `max_distance=1`,
`consent_required=true`, `reliability=1`, `loss=0`, `latency=1`, and
`broken=false`. Directed edges or graphs and multi-graph extensions are not
supported.

```sh
mycelial-network graphml-to-edge-list network.graphml nodes.csv edges.csv
mycelial-network edge-list-to-graphml nodes.csv edges.csv network.graphml
```

## CSV edge lists

CSV uses UTF-8 with a header. The node file requires `id,x,y`; optional
columns are `resource,opted_in,resource_capacity,regeneration_rate,role`. The
edge file requires `source,target,max_distance`; optional columns are
`consent_required,reliability,loss,latency,broken`. The CLI converter emits
all columns. Direct API functions `load_graphml`, `write_graphml`,
`load_edge_list`, and `write_edge_list` are available from the package.
