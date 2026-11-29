# Measurement workflow

Revision 2 asks for claims to be tested as separate links in a chain. This
repository supports one narrow step: importing repeated communications-link
trials into a graph scenario. It does not collect measurements, control
instruments, model tree biology or antenna physics, or test a human interface.

## Separate the questions

1. **Sensor node and power source:** prior engineering work is identified in
   Revision 2, but is not independently reviewed or reproduced by this
   project. Keep power-generation and sensing evidence separate from
   communication range.
2. **Plant electrical activity:** record biological observations, controls,
   and environmental conditions as a separate research dataset. Correlated
   signals do not alone establish propagation or information transfer. This
   repository does not ingest or analyze plant-potential time series.
3. **Antenna or communication link:** compare predeclared conditions such as
   living-tree, dead-wood, cut-stump, and no-tree controls. Use the same
   measurement definition, equipment settings, tested distances, and
   repetitions across conditions. Record environmental covariates alongside
   the original data; the link-calibration command does not adjust for weather
   or other covariates.
4. **Touch-to-device link:** this is a separate electronics hypothesis.
   The future target is a modem-mounted, non-invasive hand dock for deliberate
   dry touch or mechanical input. There is no human-contact, physiological
   sensing, body-channel, BCI, or CNS test in this repository. Do not treat a
   successful touch input or device-mediated packet test as evidence of a
   direct biological or neural channel.
5. **Network simulation:** only after measurement review, import link trials
   for a selected condition. Treat the resulting simulation as a prediction
   conditional on the measurements and model assumptions, not as validation
   of the proposed mechanism.

Before collecting data, define the hypothesis, controls, outcome metrics,
exclusion rules, and analysis. Preserve failed trials and null results.
Separate calibration and validation observations where feasible, and seek
independent replication. Keep environmental context with the original
dataset, but do not add personal data or precise site coordinates to shared
scenario files.

## Link-measurement CSV

Start from [the blank template](../examples/link-measurements-template.csv).
Use one row per endpoint pair, condition, and tested distance; repeated rows
at the same distance are pooled. Required columns:

| Column | Meaning |
|---|---|
| `source`, `target` | Existing scenario edge endpoints |
| `condition` | Predeclared test or control condition; calibration selects one exact label |
| `distance_m` | Tested separation in meters |
| `attempts`, `successes` | Packet attempts and successful deliveries for the row |
| `latency_ms` | Mean latency among successful deliveries; blank if there were none |
| `loss_fraction` | Separately measured normalized signal-strength loss in `[0, 1]`; not packet-drop rate, blank if there were no successes |

Use the same documented definition of `loss_fraction` for all observations.
It is a deliberately narrow input compatible with this simulator's
attenuation parameter; it is not automatically derivable from packet
reliability. The CSV parser rejects malformed rows and unrecognized headers.

Example command:

```sh
mycelial-network calibrate scenario.json measurements.csv \
  --condition living_tree \
  --minimum-reliability 0.95 \
  --tick-duration-ms 1000 \
  --output calibrated-scenario.json
mycelial-network validate calibrated-scenario.json
mycelial-network run calibrated-scenario.json --output report.json
```

The calibration threshold is an analysis choice, not a universal scientific
standard. For each existing scenario edge, the software chooses the furthest
consecutive tested distance meeting that threshold. Metrics come from that
distance only. If the nearest tested distance fails, the edge remains
uncalibrated; a failed test stops consideration of farther distances. The
software neither interpolates nor extrapolates. Tests at a finite set of
distances do not establish continuous-range performance between them. The
simulator nevertheless treats all separations up to its configured
`max_distance` as reachable; this binary range assumption is not itself a
measurement.

`latency_ms` is converted to positive integer ticks by rounding up relative to
the required `--tick-duration-ms`. A calibrated edge's empirical success
fraction becomes `reliability`; its `loss_fraction` becomes `loss`. These
values remain fixed at all in-range simulated distances, which is an
abstraction rather than a propagation model.

The output scenario embeds the source CSV SHA-256, selected condition,
threshold, tick duration, per-edge observation summaries, and an explicit
list of edges that were not calibrated. Keep the CSV with the scenario: the
hash is for traceability, not authentication or a substitute for source-data
review. Versions 3 and 4 remain loadable; calibration writes schema
version 5.

## Human and biological boundaries

This workflow specifies data representation, not a field protocol or device
design. No measurements involving people, nervous systems, stimulation,
medical devices, or public infrastructure are part of the simulator. Any
future study involving people, biological materials, or field installations
requires appropriate independent scientific, ethics, safety, privacy, and
regulatory review before it is designed or conducted.
