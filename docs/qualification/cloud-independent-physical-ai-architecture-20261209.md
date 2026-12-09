# Architecture decision: cloud-independent Physical AI foundation
Date: 2026-12-09. Owner direction: keep the core architecture cloud-independent; Azure is an optional integration, never a mandatory dependency.
Status: governing target architecture; not physical deployment or production certification.

## Core and optional boundaries

ORQEVIA is the governed, portable coordination and evidence plane. Local Linux/container runtime, local inference, deterministic execution, durable tenant storage, identity, policy, quota, audit, recovery and operator interfaces must be independently operable without Azure, Vercel, cloud credentials, cloud DNS, or internet connectivity after installation. This is a target acceptance requirement, not a claim that all existing products already operate offline. Installation dependencies and signed model/package acquisition must be separately retained and qualified for truly disconnected recovery.

The ABEX owner workspace remains separate and protected. DELL/ABEX hardware suitability, state and access need current host evidence. Do not expose either host as an external enterprise gateway. Independent local/on-premises staging can precede any optional cloud integration.

Azure, other clouds and hosted inference are adapters at explicit network and authorization boundaries. Azure IoT/monitoring/identity/storage/inference are optional candidates only; no mandatory Azure account, tenant, managed identity, SDK, service endpoint or paid subscription in core startup, local authorization, device safety or recovery. A cloud provider outage, invalid credentials, or disabled adapter must not break the local safety loop. Cloud telemetry and inference require explicit data classification, consent, scoped credentials, egress policy and budget. No automatic cross-provider fallback or paid dispatch. Keep configuration and interface contracts portable. Vercel may host public discovery surfaces; it is not a physical control dependency.

## Physical AI target layers

1. Device and sensing adapters: read-only acquisition first, calibrated sensors, timestamps, uncertainty, provenance, bounded sampling and stale-data detection. VELYQUA aquatic sensing is a candidate use case, not installed or calibrated hardware.
2. Local intelligence: deterministic validation, state estimation and approved local inference. Separate observations from predictions; model outputs cannot be direct actuator commands.
3. Independent deterministic safety controller: device-specific interlocks, safe limits, watchdogs, independent manual override and emergency stop. A qualified device controller owns safe-state behavior; no reliance on network, LLM, cloud availability or ORQEVIA for life-critical protection.
4. ORQEVIA governance: scoped identity, evidence, policies, operator-approved proposals, action expiry, replay/conflict rejection, bounded admission and durable audit. Default actuator authority is DENY. No arbitrary shell, URLs or physical actions from model output.
5. Optional cloud adapters: analytics, backups, remote read-only dashboards or explicitly authorized inference. No implicit write/control path; disruption cannot disable local safety.
6. Product boundaries: VELYQUA monitors aquatic conditions; Maxwell supplies bounded operational calculations; The Portal/Living Worlds support research and simulation; Sky Tablet supports research; Authority Engine publishes truthful public evidence. Each retains separate data and runtime ownership. Coursework excluded.

## Acceptance gates before real physical actuation

P0: prove core independent startup and local authorized synthetic execution with external egress denied, cloud credentials absent, retained dependencies and local persistence. Existing private canary supports this partially, not full offline provisioning.
P1: define versioned sensor/observation schema with units, quality, calibration, expiry and source. Simulated signals only; no acquisition from real hardware until device and ownership verified.
P2: deterministic simulator and digital twin; test missing/stale/invalid/out-of-range data, sensor disagreement, disconnect, replay and restart. Advisory results only.
P3: shadow-mode real sensing, after authorized hardware verification and device-specific engineering review. Compare against reference instruments; retain provenance and safety boundaries. No automatic actuation.
P4: independently validated device safety controller, manual stop/override and bounded commands with device-specific hazard analysis, human authorization, rate limits and feedback. Hardware-in-loop only after approved test plan and safe isolation.
P5: controlled physical pilot with separately approved operating limits, qualified hardware, fail-safe testing, independent review, rollback and evidence. No live physical capability, autonomous control or commercial SLA claim until verified.

## Current evidence and limits

Private canary run 48217562146: 27 targeted checks, actual non-root gateway, isolated PostgreSQL, persistent synthetic tenant receipt with matching digest after container replacement and PG restart, 429 after durable quota exhaustion, cloud plan denied. Internal Docker network and no published ports. Build dependencies acquired before runtime; not a fully offline install/recovery proof. This did not exercise a sensor, actuator, Azure adapter or physical safety controller. Prior independent runtime run 48217219199: 22 expected startup/denial checks, no admitted DB operation. Integrated candidate archive at 1dbca204f50a56010ee34d9be256d40d0925c092.

Actual live operational acceptance remains blocked by independent host authorization, durable storage and deployment configuration. No new cloud resources, billing, public ingress, physical actuation, device installation or product push. Vercel hold remains intact.
