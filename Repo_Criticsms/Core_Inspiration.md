# Core Inspiration

I took a class with Christopher Penczak of the Temple of Witchcraft Book Series.
The class name and date are not recorded in this repository.

The implication of the class was that every tree was a network node connecting
to the human nervous system merely by touching the bark, allowing a global
organic internet connection directly with the central nervous system.

While this does not hold up scientifically, it inspired this project through
the lens of futurism and bio-computing. The original idea was speculative:

> What if every tree could be used as an ad-hoc network antenna for an organic
> internet interfacing with the central nervous system non-invasively?

## Operational meaning of "literal"

The project implements **one software abstraction**: a discrete graph in which
nodes may be labeled `tree_relay` or `human_endpoint`. It does not implement
or claim the biological, neurological, radio, or geographic parts of the
original vision.

In this repository, "literal" means that the nodes and endpoint terminals are
made explicit in executable scenarios and reports. It does not mean that:

- touching bark creates a CNS interface;
- a tree or trunk is a radio antenna;
- fungal or plant physiology carries packets;
- a synthetic endpoint represents a real person or medical condition; or
- the simulated graph is a global network.

## Four claims

| Claim | Scientific status | Repository status |
|---|---|---|
| A tree is a network node | Real only as a broad systems analogy | **Partially modeled**: `tree_relay` is a graph-node role label |
| A tree can be an ad-hoc antenna | Speculative; no demonstrated general mechanism | **Absent**: no RF, propagation, antenna, or device model |
| Bark contact links to the human CNS | Unsupported | **Absent**: no neurological or bioelectronic interface |
| The network is global | Unsupported for the real-world claim | **Absent**: coordinates and coverage are local and illustrative |

The repository currently satisfies only the first claim as a shallow software
analogue. It must not be described as rebuilding or proving the physical idea.
