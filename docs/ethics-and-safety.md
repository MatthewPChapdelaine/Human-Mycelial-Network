# Ethics, consent, and safety principles

This project is exploratory. The principles below are design constraints for further work, not a claim that the current prototype satisfies them.

## Consent and participation

- Participation must be opt-in, understandable, revocable, and available without penalty.
- A node or community must be able to leave; disconnection must not silently erase a participant's rights or obligations.
- The simulator's `opted_in` value is only a test input. It is not consent from a person or organization.
- Community members—not only technical operators—should define acceptable data, purposes, and governance.

## Privacy and power

- Prefer aggregate, purpose-limited measurements over identifiable data.
- Do not collect location or personal data merely because a prototype can represent coordinates.
- Define retention and deletion before collection; avoid secondary use without renewed authorization.
- Document who can operate, inspect, update, and disable each component, including unequal access and failure impacts.

## Safety boundary

- This repository contains no wet-lab methods and does not authorize biological experimentation.
- `tree_relay` and `human_endpoint` are software labels only. The project does
  not model, build, or specify tree antennas, neural interfaces, CNS links, or
  medical devices.
- The intended hand dock is a modem-mounted, non-invasive dry-touch or
  mechanical human-computer interface. It must not puncture skin, deliver
  electrical output to a participant, restrain the hand, or be described as
  physiological sensing.
- Any future participant-facing trial beyond ordinary, reviewed touch-interface
  usability testing requires independent safety, ethics, privacy, accessibility,
  and legal review.
- The first tree-adjacent setup must not damage or materially burden the tree.
  No drilling, cutting, implantation, bark removal, tight mounting, constricting
  straps, or damaging adhesive is permitted.
- Do not connect the simulation to biological materials, medical systems,
  public infrastructure, or actuators.
- A “non-invasive” framing does not establish feasibility, safety, consent, or
  regulatory status for any human interface.
- A real pilot would require domain-specific safety, security, privacy, accessibility, and legal review, plus a rollback and incident-response plan.
- Treat research results as uncertain until checked against primary sources and independent replication.
