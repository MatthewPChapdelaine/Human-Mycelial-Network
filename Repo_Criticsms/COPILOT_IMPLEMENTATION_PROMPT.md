# Copilot Implementation Brief
## Human Mycelial Network: Tree-Adjacent Modem + Non-Invasive Hand Dock

**Document purpose:** This is the controlling implementation prompt for revising this repository. Add this file to the repository root, open it in GitHub Copilot Chat/Agent, and ask Copilot to carry out the work described here.

**Project direction:** Move the project from a purely abstract tree-relay simulator toward a research and engineering program for a real, testable physical arrangement: **a living tree beside a modem/gateway, with a person able to connect a bare hand to a dedicated, non-invasive interface on the modem.**

---

## 1. The product idea - preserve this exact physical picture

The first real-world unit is intended to have three visible parts:

1. **A real, living tree.** The tree is next to the equipment. It is not a metaphor, a virtual node, or a substitute computer. The project is investigating whether a useful and reproducible tree-related signal or coupling can be measured and used. The mechanism is not yet established.
2. **A modem / gateway beside the tree.** This is conventional electronic equipment. It contains or connects to the measurement interface, processes data, manages the human interface, and may eventually connect to other network nodes using ordinary communications technology.
3. **A non-invasive hand dock on the modem.** A person places or rests a bare hand on a purpose-built contact surface that is part of, or physically connected to, the modem. The hand does not plug into the tree. No puncture, implant, surgery, skin break, or invasive attachment is part of the concept.

The desired experience is simple: **a person docks a hand at the modem, and the modem provides the electronic bridge between that person and the tree-side system.** The tree-to-modem channel and hand-to-modem channel must be tested as separate engineering problems before they are integrated.

Do not quietly change this into an ordinary computer network with a tree-shaped case, a decorative plant, or a metaphor-only simulation. Equally, do not claim that the tree already functions as an antenna, router, biological computer, or proven communications medium. The purpose of the project is to discover what can actually be built and demonstrated.

## 2. The intended architecture

Use the following as the target architecture. It is a research architecture, not a claim that any biological link has already been demonstrated.

```text
                 REAL, LIVING TREE
                         │
        Non-invasive sensing / coupling research
        (mechanism to be established by evidence)
                         │
                         ▼
              TREE-SIDE MEASUREMENT FRONT END
                         │
                         │
                         ▼
       ┌─────────────────────────────────────────┐
       │            MODEM / GATEWAY              │
       │                                         │
       │  • signal acquisition and conditioning  │
       │  • data validation and provenance       │
       │  • local processing and routing         │
       │  • consent and privacy controls          │
       │  • status / user feedback                │
       └─────────────────────────────────────────┘
                         ▲
                         │
             Isolated human-interface input
                         │
                NON-INVASIVE HAND DOCK
                         ▲
                         │
                    BARE HAND

            Optional conventional network uplink
                  (later, not assumed)
```

Treat these as separately testable links:

- **Tree → modem:** Can a non-invasive instrument or coupling method obtain a repeatable, useful signal associated with a living tree? What exactly is measured? Is it a biological signal, an environmental signal, an electromagnetic effect, or ordinary interference? Do not assume the answer.
- **Hand → modem:** Can a person intentionally interact with the modem through a comfortable hand-contact surface? The initial version may use ordinary capacitive/touch sensing and deliberate user input. That proves a hand-operated interface, not a biological network or neural channel.
- **Modem → network:** Can the modem encode, store, route, and exchange explicitly authorized digital messages over an ordinary, separately identified communications link? This is conventional networking and must not be misattributed to the tree.
- **Integrated path:** Only after the individual links work should the project test whether information can pass through the complete tree-side / modem / hand-dock arrangement in a useful, repeatable way.

The modem is the translation and gateway component. It must not be represented as proof that the tree itself has transmitted a message.

## 3. Scientific and engineering honesty

The repository currently describes a deterministic-by-seed graph simulator. Its `tree_relay` and `human_endpoint` roles are abstract labels. Its current README, `docs/core-inspiration.md`, `docs/measurement-workflow.md`, `docs/scenario-format.md`, `docs/research-notes.md`, and `docs/ethics-and-safety.md` contain important research boundaries. Preserve and improve those boundaries.

Use evidence labels consistently:

- `concept`: a proposed design or question, not tested.
- `hypothesis`: a testable proposed mechanism.
- `simulated`: produced by a software model, not a physical measurement.
- `bench_tested`: measured with a documented test fixture in a controlled bench setup.
- `field_observed`: measured in a real environment with conditions and controls documented.
- `independently_replicated`: repeated by an independent party or team using a sufficiently documented method.

For every performance or biological statement, make clear which evidence label applies. A simulated link is not a measured link. A measured voltage or environmental fluctuation is not automatically information transfer. Correlation is not causation. A successful digital packet sent by the modem is not evidence that a tree transmitted it.

Do not invent measurements, performance figures, citations, hardware test results, certifications, or scientific consensus. Preserve null results and failed trials. Use primary scientific or standards sources for newly introduced factual claims; record stable links/DOIs, publication dates, methods, controls, sample sizes, and limitations in the evidence ledger. Mark claims that cannot be verified as unresolved.

Do not present direct bark-to-central-nervous-system (CNS) communication, brain connection, telepathy, or neural coupling as an established capability or an implementation requirement. The described hand dock is a physical human-computer interface at the modem. Any future physiological sensing would be a separate optional research topic requiring independent expert review.

## 4. Non-invasive means non-invasive in practice

### 4.1 Tree-side boundary

The first prototype must not damage or materially burden the tree.

- No drilling, cutting, tapping, nails, screws, implanted probes, injected materials, girdling, or removal of bark or living tissue.
- Do not use tight straps, clamps, adhesives, or mounts that could abrade, constrict, heat, or otherwise injure the tree.
- Prefer an independent stand, tripod, or enclosure placed beside the tree and non-contact observation methods for initial studies.
- If a later research method requires any sensor to touch the tree, require a documented method review and appropriate arboricultural/scientific approval before proposing it as a field procedure. Do not give casual instructions for attaching equipment to a living tree.
- Separate tree biology from the surrounding environment. Record relevant environmental variables and include no-tree, non-living material, and/or instrument-only controls where appropriate to the hypothesis.

### 4.2 Human hand-dock boundary

The first hand dock should be a comfortable, accessible, dry-contact or capacitive/touch interface that detects intentional interaction without puncturing or breaching skin.

- No needles, implants, surgery, adhesives that injure skin, forced restraint, or required conductive gel.
- Start with passive touch/capacitive interaction or a mechanically activated input. The first prototype must not intentionally pass current through a participant, stimulate nerves or muscles, or deliver electrical output to the body.
- Do not design a direct CNS, brain, nerve, or muscle interface.
- Do not require a hand to be held in an uncomfortable position or pressed against a surface. Allow immediate withdrawal and provide an obvious disconnect.
- Prefer output to the participant through an ordinary display, light, or speaker rather than electrical stimulation or unreviewed haptic output.
- Do not describe a hand-touch input as physiological sensing. If later work proposes skin-impedance, electrodermal, or biopotential measurements, treat that as a separate future module and require a documented electrical-safety review, appropriate expert oversight, ethics review where applicable, and a clear explanation of what is being measured.

### 4.3 Electrical and environmental safety

This prompt is not an electrical construction specification. Do not generate wiring instructions or a DIY circuit that places an unreviewed electrical path on a human body.

- Keep early human-contact interface experiments separate from mains-powered equipment. Prefer a battery-powered, electrically isolated prototype for any approved contact testing.
- No exposed mains, high voltage, unisolated USB/programming connection, charging connection, or other conductive path may be accessible while a person is using the hand dock.
- Hardware touching or near a person requires review by a qualified electrical-safety professional against applicable standards before human use. Do not claim compliance or certification without documentation.
- Outdoor operation requires its own review for moisture, condensation, grounding, lightning, enclosure rating, temperature, and public access. Do not connect an experimental device to public infrastructure.
- Define stop conditions before any physical trial. Stop immediately for discomfort, tingling, heat, skin irritation, unexpected electrical behavior, moisture ingress, or any sign of tree damage.
- The software must never be described as safety-certified or suitable for medical, emergency, or infrastructure use.

## 5. What Copilot must do in this repository

Work in the existing repository. Begin by inspecting the full tree, current tests, schemas, package APIs, command-line interface, documentation, and contribution rules. Do not assume the online repository is unchanged from the local checkout.

### A. Reframe the project without discarding its useful foundation

1. Update `README.md` so the primary vision is the physical tree + adjacent modem/gateway + non-invasive hand dock. Explain that the repository is currently a software research foundation and that physical feasibility remains to be demonstrated.
2. Keep the existing deterministic graph simulator useful as a planning and network-topology tool. Clearly label it as a simulator and avoid presenting its outputs as physical results.
3. Preserve existing CLI behavior, scenario compatibility, interchange formats, and tests unless a specific, justified change is necessary.
4. Do not delete or casually rename `tree_relay`, `human_endpoint`, schema fields, or existing examples. If a schema change is genuinely needed, make it additive where possible, version it explicitly, document migrations, and test older supported versions.
5. Keep the package's current lightweight approach and zero-runtime-dependency goal unless a concrete, reviewed requirement justifies a dependency.

### B. Add a concrete system concept document

Create `docs/physical-system-concept.md`. It must include:

- The product vision from Section 1 of this prompt.
- A component inventory: living tree, tree-side measurement/coupling front end, modem/gateway, hand dock, optional conventional network uplink, power and enclosure boundary.
- The block diagram from Section 2, refined if useful.
- A clear distinction between the physical components and their software representations.
- The separate tree-to-modem, hand-to-modem, modem-to-network, and integrated-path questions.
- Candidate classes of tree-side measurement to investigate, without selecting a mechanism as proven. Explain what each could measure and what it cannot establish.
- A minimum viable proof-of-concept definition that can yield a meaningful positive or negative result.
- Known unknowns, risks, dependencies, and explicit non-goals.

### C. Add an experimental roadmap

Create `docs/physical-prototype-roadmap.md` with staged gates. Each stage must state its question, setup category, controls, data to record, pass/fail or stop conditions, evidence label earned, and what the result would and would not prove.

Required stages:

1. **Desk research and hypothesis selection.** Review primary sources and identify plausible non-invasive ways to observe or couple to a living tree. Do not assume an antenna mechanism or biological communications channel.
2. **Bench verification of the modem and hand dock.** Start with simulated tree-side input and a simple capacitive/touch hand dock. Verify that deliberate hand interaction is detected and translated to ordinary digital data. Use a safe test fixture before any human-contact test.
3. **Tree-adjacent measurement study.** Use an actual living tree and an independent, non-damaging measurement setup. Compare predeclared control conditions such as instrument-only/no-tree and suitable non-living-material controls. Control or document instrument settings, geometry, weather, moisture, temperature, humidity, electromagnetic background, and other plausible confounders.
4. **Repeatability and information-content assessment.** Preserve raw measurement data appropriately, calibrate instruments, repeat observations, use a predeclared analysis, and test whether any measured signal carries information beyond environmental or instrument artifacts. Do not infer a communications channel from a correlation alone.
5. **Integrated gateway demonstration.** Only after the tree-side and hand-side functions independently pass their gates, test a complete demonstration in which the modem mediates a clearly identified digital message or interaction. State exactly which segment carried the data.
6. **Optional network extension.** Only after the one-tree/one-modem/one-hand arrangement works locally, consider a second gateway and a conventional network link. Keep the tree's actual role distinct from ordinary radio, Wi-Fi, Ethernet, cellular, or other transport.

Do not prescribe human physiological experiments, tree injury, or electrical stimulation as a stage. Any participant-facing trial beyond ordinary, reviewed touch-interface usability testing requires the relevant independent safety, ethics, privacy, and legal review first.

### D. Update research and safety documentation

Review and revise these existing documents so they agree with the new project direction:

- `docs/core-inspiration.md`
- `docs/measurement-workflow.md`
- `docs/research-notes.md`
- `docs/ethics-and-safety.md`
- `SECURITY.md`
- `CONTRIBUTING.md` if needed

The updated text must no longer say that a human hand interface is outside the future project direction. Instead, it should say that a non-invasive modem-mounted hand dock is now the target interface, while no human physiological, neural, or CNS connection is implemented or established.

Keep the distinction between an ordinary touch interface and physiological sensing. A hand-operated capacitive button is not a neural interface. A plant measurement is not automatically a tree communications link. A modem's conventional network connection is not tree-mediated transmission.

In `SECURITY.md`, define the boundary between the current offline simulator and any future prototype software. State clearly that no hardware, sensor, network, or body-facing device control should be enabled by default. Document that live I/O would require a separately reviewed design, explicit user configuration, threat model, and safety assessment.

### E. Establish an auditable data/evidence model

If the current code can support this cleanly without compromising compatibility, add a small, documented way to describe observations or link trials with:

- observation identifier (non-identifying),
- source component and measurement category,
- evidence status,
- timestamp with timezone or a clearly specified relative-time basis,
- units and measurement definition,
- instrument/sensor identity and calibration status,
- experimental condition and control condition,
- repetitions / attempts / successes where applicable,
- environmental covariates where relevant,
- uncertainty or known limitations,
- provenance for source files (such as a content hash) without treating a hash as proof of authenticity.

Do not place personal information, raw biometric data, exact home addresses, or precise sensitive site coordinates in public scenarios or examples. Do not create fabricated data to make an example appear successful. Use synthetic data only when clearly labeled `simulated` and include at least one null or failed example where useful.

Do not add live sensor drivers, hardware control, body-facing electronics, network listeners, telemetry, or cloud uploads as part of this documentation revision. If a future abstraction is useful, use explicit interfaces and mocks only, with no implicit hardware access or automatic network activity.

### F. Keep examples honest and useful

- Retain the existing hypothesis scenario and clearly explain it remains an abstract graph example.
- Add a clearly labeled conceptual architecture example only if the existing schema can represent it without misleading semantics. Otherwise, use a diagram or documentation example rather than bending the simulation schema.
- Add no fabricated field measurements.
- Ensure example names and reports distinguish `simulated` outcomes from measured observations.

### G. Tests, quality, and final report

- Add or update focused tests for every code behavior changed.
- Test supported legacy scenario versions, schema validation, malformed input, CLI behavior, deterministic seeded behavior, and import/export compatibility where applicable.
- Run the repository's prescribed quality check (`make check`) and any additional relevant tests.
- Check documentation links and remove contradictory statements left behind by the revision.
- Do not weaken existing tests or safety checks merely to make the build pass.
- At the end, report files changed, key design decisions, tests run and outcomes, unresolved questions, and any task intentionally deferred because it requires physical hardware or expert review.

## 6. Proposed project vocabulary

Use these terms consistently:

- **Tree-side measurement:** data observed from or near the living tree. This term does not imply communication.
- **Tree-coupled link:** a communications path for which controlled experiments have demonstrated the tree has a measurable role. Do not use this term before the evidence supports it.
- **Modem/gateway:** the conventional electronic device that receives inputs, processes data, manages the hand dock, and optionally routes digital messages.
- **Hand dock:** the non-invasive, modem-mounted contact surface through which a person intentionally interacts with the system.
- **Human participant:** a person who voluntarily uses the hand dock. Do not use `human_endpoint` as if it represented a biological or neural connection.
- **Conventional network link:** an ordinary digital transport path such as Ethernet, Wi-Fi, or cellular. Name it explicitly when used.
- **Mycelial network:** the long-term distributed-system vision. Do not imply that fungal networks, plant roots, or trees have been shown to carry the system's digital messages unless a specific experiment demonstrates that claim.

Avoid loose phrases such as “the tree sends a message” when the measurement is actually a sensor reading transmitted by an electronic modem. Prefer exact descriptions such as “the sensor recorded a tree-adjacent measurement; the modem transmitted the digital record over Wi-Fi.”

## 7. Acceptance criteria

The revision is complete when all of the following are true:

- The README describes the real target arrangement: a living tree beside a modem/gateway and a non-invasive hand dock on the modem.
- A new physical system concept document explains the complete architecture and its unknowns.
- A new staged roadmap defines measurable experiments and evidence gates.
- Existing research, measurement, ethics, security, and contribution documents agree with the new direction.
- The simulator remains explicitly identified as a simulator and its existing useful behavior is preserved.
- No document claims a proven tree antenna, tree-powered internet, biological data network, direct CNS connection, or demonstrated end-to-end tree-human communications path without evidence.
- No unsafe body-current, nerve-stimulation, invasive tree procedure, or unreviewed hardware build instructions are added.
- There is no automatic sensor access, network activity, telemetry, or hardware control introduced by the revision.
- Examples contain no fabricated physical measurements or personal data.
- Tests and `make check` pass, or any pre-existing failure is explicitly identified and not disguised.
- Copilot's final report distinguishes completed software/documentation work from physical experiments and expert reviews that remain outstanding.

## 8. Instructions for Copilot's working style

1. **Implement, do not merely restate this prompt.** Inspect first, then make the repository changes.
2. Work in small, coherent batches. Keep the existing project usable after each batch.
3. Where requirements are ambiguous, preserve the physical vision and choose the least assumptive, safest implementation. Record unresolved scientific questions rather than inventing answers.
4. Do not silently narrow the vision to a decorative tree or a generic touch-screen app. Do not inflate it into unsupported claims about biological or neural communication.
5. Do not add dependencies or architecture for hypothetical future functionality without a concrete need.
6. If a proposed code or hardware change would require specialist review, stop short of implementing the unsafe portion, document the dependency, and continue with safe documentation, interfaces, tests, and mocks.
7. Keep the language direct and practical. The project is an attempt to make a real thing, and its documentation should make it easier to test reality rather than merely describe an attractive metaphor.

**End of implementation brief.**
