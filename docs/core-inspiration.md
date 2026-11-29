# Core inspiration and research boundaries

## The question

The [Revision 2 brief](../Repo_Criticsms/Core_Inspiration_Revision_2.md)
describes a course-inspired idea: trees as nodes that might
relay information between people, with a much more speculative extension to
human nervous-system connectivity. The brief itself recognizes that this
interpretation is not scientifically established. This repository treats it
as a futurist question to examine, not as evidence or a demonstrated
capability.

The software question is deliberately narrower:

> If a hypothetical network had tree-relay nodes and consenting human
> endpoints, what coverage and delivery times would follow from a stated set
> of abstract graph assumptions?

## Claim alignment

The project is a deliberately narrow interpretation of four ideas in the
course-inspired brief:

| Claim or research direction | Status |
|---|---|
| Trees hosting or powering sensor nodes | Revision 2 identifies prior engineering work; it is not independently reviewed or reproduced here. `tree_relay` remains a graph label. |
| Tree-related antenna effects | A research hypothesis, not a simulator capability. Offline measured link trials can calibrate graph parameters, but do not validate an antenna explanation. |
| Plant electrical activity and fungal networks | Not modeled. Correlation must be distinguished from propagation, information transfer, and shared environmental drivers. |
| Non-invasive modem-mounted hand dock | Target interface for future work; ordinary dry or capacitive touch is not implemented or tested here. It is distinct from physiological, neural, or CNS sensing. |
| Direct bark-to-CNS connection | Unsupported by evidence available to this project; not modeled or proposed. |
| Global organic internet | Not implemented; results remain finite graph simulations. |

## What "literal" means here

"Literal" means that scenario authors can explicitly use the two terminal role
labels, run a delivery simulation, and inspect an output report. It does **not**
mean that the software has reproduced the original biological or neurological
vision. The claim is evaluated as a graph-design experiment, not as evidence
about trees, radio, fungi, or human physiology.

## How the code represents the idea

Scenario nodes can be labeled `tree_relay` or `human_endpoint`. A relay is
still just a graph vertex. A `human_endpoint` is a terminal participant: it
can originate its own synthetic signal, but a signal received there is not
forwarded through it. Link values may be scenario assumptions or may be
imported from a documented packet-trial CSV using the calibration workflow.
Calibration records its data hash and condition, uses observed values only,
and does not establish that the experiment is valid or explain its results.

The report's synthetic human-endpoint coverage is:

`reached opted-in human_endpoint nodes / all opted-in human_endpoint nodes`

It measures graph reachability for the configured simulation only. It is not
a measure of human communication, neural activity, safety, efficacy, or
accessibility. With no opted-in endpoint nodes, reported coverage is `0.0`.

## Explicit non-goals

- No CNS, neural, medical, or bioelectronic connection is modeled, built, or
  specified.
- No non-invasive hand-dock hardware is built or controlled by this repository.
  Future dry touch or mechanical interaction would be a human-computer
  interface, not proof of physiological sensing.
- No sensor, transmitter, antenna, device, tree, person, or external network
  is accessed or controlled. The optional calibration command only reads a
  CSV and writes a scenario file.
- No biological, physiological, or electromagnetic behavior is inferred from
  the graph's synthetic values.
- No scenario result should be used to guide medical, emergency, or
  infrastructure decisions.

Calling an idea “non-invasive” does not establish that it is possible or
safe. Any future claim about tree-mediated communication or human interfaces
would require independent primary-source review, measured evidence, and
appropriate domain-specific safety, ethics, privacy, and regulatory review.
This software project supplies none of that evidence.

## Questions for a future evidence review

- What is known, from reproducible primary research, about tree-related
  electrical or electromagnetic effects, and how are those effects measured?
- Is there evidence that any such effect can carry useful information over a
  defined distance or through an independently validated communications
  system?
- What established boundaries and risks apply to non-invasive human-computer
  interfaces, and what claims about CNS communication are unsupported?
- Which environmental, privacy, consent, accessibility, and governance issues
  would need review before even a non-clinical field study?

Until those questions have credible, independently reviewed evidence, tree
relay and human endpoint roles remain labels in a generic graph simulation.
See the [evidence ledger](research-notes.md), the
[measurement workflow](measurement-workflow.md), and
[safety principles](ethics-and-safety.md).
