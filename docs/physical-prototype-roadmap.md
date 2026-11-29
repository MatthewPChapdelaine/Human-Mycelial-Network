# Physical prototype roadmap

Every stage is gated by a question, documented setup and controls, preserved
data, and predeclared stop/pass rules. The highest evidence label earned for
software-only or desk work is `concept`, `hypothesis`, or `simulated`; no
stage earns `bench_tested`, `field_observed`, or
`independently_replicated` without actual controlled evidence.

## 1. Desk research and hypothesis selection

- **Question:** which non-invasive tree-adjacent mechanism is plausible,
  measurable, and distinguishable from environmental or instrument effects?
- **Setup:** primary-source review of candidate measurement classes.
- **Controls:** compare mechanism-specific predictions, limitations, and
  alternative explanations.
- **Data:** stable links or DOIs, publication dates, methods, controls,
  sample sizes, uncertainties, and unresolved claims.
- **Pass/fail or stop:** pass only for a falsifiable, documented hypothesis
  with a feasible non-damaging method. Stop if claims depend on unverified
  sources or require invasive tree or participant procedures.
- **Evidence label earned:** `concept` or `hypothesis`.
- **What it proves:** prioritizes a test. It proves no physical effect or link.

## 2. Bench verification of modem and hand dock

- **Question:** can a simulated tree-side input and reviewed hand dock
  produce ordinary digital data?
- **Setup:** battery-isolated, mains-free test fixture; simple
  capacitive/touch or mechanical input; no participant-facing power output.
- **Controls:** untouched, shielded, repeated-input, and simulated-no-input
  conditions. Human-facing tests require an appropriate review first.
- **Data:** timestamps, instrument settings, attempts, detections,
  false-positive and false-negative behavior, calibration, limitations.
- **Pass/fail or stop:** pass with a predeclared repeatability threshold.
  Stop for discomfort, unexpected behavior, heat, moisture ingress, or
  electrical-safety concerns.
- **Evidence label earned:** `bench_tested` only after controlled data exists.
- **What it proves:** ordinary fixture behavior. It proves no tree or
  physiological channel.

## 3. Tree-adjacent measurement study

- **Question:** can any tree-associated measurement vary reproducibly under
  living-tree conditions without damage?
- **Setup:** independent stand or enclosure, non-damaging observation, and
  predeclared instrument geometry. The first study uses no drilling, cutting,
  implanted probes, bark attachment, or constraining mounts.
- **Controls:** instrument-only/no-tree and suitable non-living-material
  conditions, with living-tree and environmental comparisons.
- **Data:** raw data, settings, geometry, weather, moisture, temperature,
  humidity, electromagnetic background, calibration, repetitions, and exact
  conditions.
- **Pass/fail or stop:** pass only against predeclared differences and null
  controls. Stop for tree damage, unsafe mounting, access risk, or instrument
  uncertainty. No proven channel is assumed on success.
- **Evidence label earned:** `field_observed` only for documented real-
  environment measurements.
- **What it proves:** a measured association or difference. It does not prove
  communication or a biological mechanism.

## 4. Repeatability and information-content assessment

- **Question:** does the measured signal contain repeatable information beyond
  environmental and instrument artifacts?
- **Setup:** repeated trials, separate calibration and validation observations,
  calibrated instruments, preserved raw data, and a predeclared analysis.
- **Controls:** instrument-only, no-tree, non-living, and environmental
  covariates. Seek independent replication.
- **Data:** repetitions, null and failed trials, uncertainty, source hashes,
  exclusions, and preprocessing provenance.
- **Pass/fail or stop:** pass only under a predeclared significance and
  robustness criterion that survives controls. Stop or downgrade if effects
  disappear or remain confounded.
- **Evidence label earned:** `independently_replicated` only after an
  independent party follows sufficiently documented methods.
- **What it proves:** repeatability of the measured effect under the tested
  conditions. It does not prove that a tree transmitted information.

## 5. Integrated gateway demonstration

- **Question:** can the modem mediate a clearly identified digital interaction
  after the hand and tree-adjacent functions pass locally?
- **Setup:** only ordinary modem processing, recorded message origin and
  destination, reviewed hand dock, and a separately named tree-side segment.
- **Controls:** with/without hand input, with/without tree-adjacent
  measurement, instrument-only, and conventional modem-only conditions.
- **Data:** segment-by-segment attempts, successes, timing, provenance,
  environmental covariates, and limitations.
- **Pass/fail or stop:** pass only if the segment carrying data is unambiguous
  and controls exclude ordinary modem-input explanations. Stop for safety,
  privacy, or evidence ambiguity.
- **Evidence label earned:** no label beyond the strongest underlying
  validated stage unless the integrated claim is independently demonstrated.
- **What it proves:** one exactly described integrated behavior. It proves
  no conventional uplink or tree biological mechanism automatically.

## 6. Optional network extension

- **Question:** can a second gateway communicate using an ordinary network
  link after the local arrangement works?
- **Setup:** reviewed Ethernet, Wi-Fi, cellular, or other conventional
  transport; no public or medical infrastructure.
- **Controls:** conventional direct transport, transport with the tree-side
  segment disconnected, and the approved local baseline.
- **Data:** network identity, transport settings, packet outcomes, provenance,
  security/threat assessment, and explicit out-of-scope conditions.
- **Pass/fail or stop:** proceed only after local gates and threat, privacy,
  and safety review pass. Stop for unwanted public routing or unreviewed
  exposure.
- **Evidence label earned:** `bench_tested` or `field_observed` applies to
  the conventional transport as measured; it does not imply tree coupling.
- **What it proves:** ordinary network behavior, not tree-mediated transport.
