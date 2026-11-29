# Core inspiration and research boundaries

## The question

The [project brief](../Repo_Criticsms/Core_Inspiration.md) describes a
course-inspired idea: trees as nodes that might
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

| Claim | Status |
|---|---|
| A tree is a network node | **Partial software analogue**: `tree_relay` is a role label on a graph vertex |
| A tree can be an ad-hoc antenna | **Not implemented**: the links use abstract distance, latency, reliability, and loss |
| Bark contact links to the human CNS | **Not implemented**: no person, body, nerve, sensor, transducer, or neural signal |
| The network is global | **Not implemented**: every result is for a finite in-memory coordinate plane |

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
forwarded through it. Link reliability, loss, latency, range, and node
resource values are inputs chosen by the scenario author. They are not
measurements of trees, radio propagation, biological processes, or people.

The report's synthetic human-endpoint coverage is:

`reached opted-in human_endpoint nodes / all opted-in human_endpoint nodes`

It measures graph reachability for the configured simulation only. It is not
a measure of human communication, neural activity, safety, efficacy, or
accessibility. With no opted-in endpoint nodes, reported coverage is `0.0`.

## Explicit non-goals

- No CNS, neural, medical, or bioelectronic connection is modeled, built, or
  specified.
- No sensor, transmitter, antenna, device, tree, person, or external network
  is accessed or controlled.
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
relay and human endpoint roles remain fictional labels in a generic graph
simulation. See the [evidence ledger](research-notes.md) and
[safety principles](ethics-and-safety.md).
