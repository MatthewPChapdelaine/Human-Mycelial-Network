# Security policy

## Scope

This repository is an in-memory research simulator, not a network daemon or
device controller. It does not open sockets, persist user data, access sensors,
or operate biological systems. Do not deploy it as an emergency-alert,
healthcare, infrastructure, or privacy-sensitive service.

## Future prototype boundary

No hardware, sensor, network, actuator, or body-facing control is enabled by
default. Live I/O must remain absent unless an independently reviewed prototype
design explicitly configures it. Any such design requires a documented threat
model, electrical-safety and environmental assessment, data and consent
boundaries, and a separately approved implementation.

The intended hand dock is limited to passive, non-invasive interaction. The
software must not introduce stimulation, skin penetration, mains access,
unisolated USB or charging paths, or physiological/CNS measurement. Outdoor
or public operation requires moisture, grounding, lightning, enclosure,
temperature, accessibility, and public-access review.

## Reporting a concern

Please report suspected vulnerabilities privately through GitHub's
[security advisory reporting](https://github.com/MatthewPChapdelaine/Human-Mycelial-Network/security/advisories/new)
when available. Include the affected version, a concise impact description,
and a minimal reproduction that does not contain real personal or sensitive
data. Do not publish information that could put people or systems at risk
before a fix is available.

The project currently has no published service-level security guarantees.
