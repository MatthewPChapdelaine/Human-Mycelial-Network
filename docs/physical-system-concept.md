# Physical system concept

## Product vision

The first real-world unit has three visible components:

1. A real, living tree beside, rather than inside or substituted for, the
   measurement equipment.
2. A modem/gateway that acquires and validates measurements, processes data,
   manages the hand dock, and may later carry digital messages over an
   explicitly identified conventional network link.
3. A dry, passive, or mechanically activated non-invasive hand dock mounted
   on the modem. A participant rests or touches the surface voluntarily.

The project is investigating whether reproducible tree-associated data can be
measured. It does not assume that the tree is an antenna, router, biological
computer, or established communication medium. The hand dock is a human-
computer interface, not a neural or CNS interface.

```text
                    REAL, LIVING TREE
                              |
       Non-invasive observation/coupling research
       (mechanism not established)
                              v
                 TREE-SIDE MEASUREMENT FRONT END
                              |
                              v
           +-----------------------------------+
           |          MODEM / GATEWAY          |
           | acquisition / validation / routing|
           | consent, privacy, status feedback |
           +-----------------------------------+
                              ^
                              |
                  ISOLATED HAND-DOCK INPUT
                              ^
                              |
                           BARE HAND

             OPTIONAL CONVENTIONAL NETWORK UPLINK
                    Ethernet / Wi-Fi / cellular
```

## Component inventory

- **Living tree:** the subject and environmental context. No drill, cut,
  nail, implant, adhesive, tight strap, bark contact, or tissue loading is
  part of the initial concept.
- **Tree-side measurement/coupling front end:** an independent stand or
  enclosure for bench or field instrumentation. It has no established
  communications mechanism.
- **Modem/gateway:** conventional battery or mains equipment, with live
  human and outdoor use requiring separately reviewed isolation and
  environmental protection.
- **Hand dock:** passive dry-capacitive or mechanical input. It must provide
  immediate withdrawal and no deliberate electrical output to the user.
- **Power and enclosure boundary:** battery-isolated early prototypes,
  enclosed electronics, moisture protection, grounding/lightning review, and
  public-access controls.
- **Optional conventional network uplink:** a clearly separate Ethernet,
  Wi-Fi, cellular, or other transport that does not become evidence of
  tree-mediated transmission.

## Physical components versus software representations

`tree_relay`, `human_endpoint`, and `generic` are abstract scenario roles.
They do not represent an actual tree, a person, or the hand dock. Node
coordinates are graph inputs. Calibration metadata records link-trial results
but not field proof. Reports use `simulated` outcomes until a physical
observation earns a stronger evidence label.

The software has no live sensor, network, actuator, or body-facing control
path. Its evidence model is descriptive and offline-only.

## Independent engineering questions

1. **Tree to modem:** can a repeatable tree-associated signal or coupling be
   measured without damaging or loading the tree? It remains unresolved
   whether it is biological, environmental, electromagnetic, or instrument
   artifact.
2. **Hand to modem:** can a comfortable, accessible dock convert intentional
   touch or mechanical action into ordinary digital input?
3. **Modem to network:** can the modem store, route, or exchange authorized
   digital messages over an ordinary conventional transport?
4. **Integrated path:** only after the first three gates pass, can the modem
   mediate a complete demonstration while the exact data-carrying segment is
   named and controls remain in place?

## Candidate tree-side measurement classes

These are candidates, not selected mechanisms or proven capabilities:

- **Non-contact optical or thermal imaging:** may observe canopy or surface
  variation. It cannot establish electrical communication or a tree-specific
  information channel.
- **Environmental sensing near the tree:** may measure temperature,
  humidity, soil moisture, light, wind, or electromagnetic background.
  These variables are confounders and possible causal sources, not evidence
  of tree signaling.
- **Shielded electrical or electromagnetic sampling:** may characterize
  fields or ordinary pickup. It cannot establish a biological origin,
  directional propagation, or meaningful information without controlled
  comparisons and predeclared analysis.
- **Independent, non-damaging acoustic or vibration sensing:** may detect
  environmental or structural motion. It cannot establish a physiological or
  digital communications role without suitable controls.

Later tree contact or invasive methods require arboricultural and scientific
review and are not a first-prototype method.

## Minimum viable proof of concept

A meaningful result could establish only one or more of:

- the hand dock produces repeatable ordinary digital inputs in a reviewed,
  isolated bench setup;
- the tree-adjacent measurement setup yields a stable, repeatable difference
  under documented, predeclared living-tree/no-tree controls; or
- neither result passes, which is a valid null or negative result.

The first positive result must not be described as tree-mediated
communication. Integrated operation is meaningful only after tree-side and
hand-side gates pass and the conventional message path is separately
identified.

## Known unknowns, risks, dependencies, and non-goals

Unknowns include the measurement mechanism, biological contribution,
environmental confounders, repeatability, and suitable sample sizes.
Risks include tree damage, participant discomfort, mains or charging paths,
moisture, public access, lightning, data privacy, and overclaiming. Required
dependencies include expert review, primary sources, instrument calibration,
data governance, and independent replication.

Non-goals include CNS or neural interfaces, stimulation, implanted or
penetrating sensors, bark attachment, physiological sensing at the hand dock,
public infrastructure connection, and any claim that the modem or graph
simulator proves the tree carried a message.
