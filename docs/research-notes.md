# Research notes and evidence ledger

This project makes no quantitative biological-performance claims. Revision 2
contains several quantitative summaries and research leads, but does not
provide complete citations or datasets for independent verification. Treat
those figures as unverified until each is traced to its primary source and
reviewed. They are not evidence for simulator behavior or engineering
requirements.

## Current claim ledger

| Topic | Project status | Evidence needed before changing that status |
|---|---|---|
| Trees hosting or powering sensor nodes | Prior engineering work is cited in Revision 2; not verified or reproduced here | Full primary citations, tested system boundaries, independent replication |
| Tree-related antenna effects | Research lead; antenna behavior is not modeled | Primary paper and data, controlled living/dead/no-tree comparisons, independent replication |
| Plant electrical signals | Biological observations are not modeled or imported | Defined signal metric, controls, environmental covariates, repeated observations, evidence separating correlation from propagation |
| Fungal information transfer | Not modeled; no network capability inferred | Primary evidence for the specific claimed transfer mechanism in a real ecosystem |
| Non-invasive hand dock | Not implemented or tested here | Bench data for a named dry-touch or mechanical channel; participant-facing tests require independent review |
| Direct bark-to-CNS communication | Unsupported and out of scope | Independent, reproducible evidence and relevant domain-specific safety and ethics review |

## Evidence review checklist

For each claim, capture:

- Full citation, DOI or stable publisher link, and publication date.
- Whether the result was peer reviewed and whether data/code are available.
- Experimental setup, sample size, controls, and exact definition of each metric.
- Data quality, missing observations, failed trials, environmental covariates,
  and whether the analysis was predeclared.
- Replication status and known limitations.
- Whether the result concerns a biological material, a hybrid device, or a software abstraction.
- Safety, environmental, and lifecycle considerations not covered by the performance result.

## Research themes to investigate

- Reproducible evidence about tree-related electrical or electromagnetic
  effects, including careful definitions of what was actually measured.
- Evidence, if any, for useful information transfer involving a tree and a
  communications system; distinguish demonstrated engineering from metaphor.
- Evidence that separates a biological signal from common weather, electrode,
  instrument, or other environmental effects.
- Scientific and regulatory boundaries of non-invasive human-computer
  interfaces, especially claims involving the central nervous system.
- Consent, privacy, accessibility, environmental impact, and community
  governance for any future research proposal.

The optional CSV calibration path accepts communications link trials only.
It does not ingest plant-potential time series, weather covariates, or
human-interface measurements. Its dataset hash provides traceability, not
authentication. The simulator's `tree_relay` and `human_endpoint` roles do
not represent biological or neural behavior. This project provides no
biological protocol, device design, medical method, or experimental recipe.
See the [measurement workflow](measurement-workflow.md) for what the
calibration path does and does not establish.
