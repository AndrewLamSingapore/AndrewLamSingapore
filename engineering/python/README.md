# Shared Python engineering foundation

Status: candidate; no application dependency or deployment change.

## Decision
Keep independent products and share small, versioned source packages, not a universal backend. The profile repository hosts the initial source-only incubator because it is neutral and already accessible; move to a dedicated package repository only if ownership or release cadence warrants it. No runtime dependency from the profile.

| Package | Scope | Gate |
| --- | --- | --- |
| lam-core | Pure validation and general contracts | Initial candidate |
| lam-data | Ingestion and provenance utilities | Two demonstrated consumers |
| lam-intelligence | Bounded evaluation and provider adapters | Two demonstrated consumers, no implicit model calls |
| lam-ops | Release/health checks and engineering tooling | Two demonstrated consumers |

Dependency direction: optional packages may depend on lam-core, never on one another by default. Product code owns domain rules, authorization, persistence, data and deployment. No shared secrets, central runtime, database or mandatory provider. Do not replace browser-native offline functionality just to increase Python metrics.

## Adoption sequence
1. Verify lam-core installation and unit tests on supported Python versions. Establish distribution terms and immutable versioned wheel/source delivery; no unpinned main-branch dependencies.
2. Pilot Sky Tablet registry text/numeric validation (labs/evidence/registry.py) with compatibility adapters and existing output/error tests. Explicitly evaluate bool and extreme-number behavior.
3. Inspect Maxwell estimator, ORQEVIA evidence validation and Flask portfolio for truly equivalent semantics. Keep signed evidence encoding, auth and submitted coursework unchanged unless separately approved/tested.
4. Evaluate VELYQUA, The Portal and Living Worlds for backend or build-time reuse without losing offline/browser behavior.
5. Authority Engine and VELYQUA Website consume generated public assets or build tools only where useful. Profile is a directory, not a service.

## Acceptance and rollback
Each extraction must document two real call sites or an explicit pilot, old/new output equivalence including invalid inputs, full existing CI and integration tests, pinned release, dependency/security review, and unchanged deployment/authorization boundaries. Use separate PRs per consumer. Roll back by reverting the consumer dependency change; keep previous releases available. Do not delete old code before the replacement is verified. Do not claim runtime or cost savings before measuring duplicated code, build duration, dependency count and operational spend against baseline.

## Evidence
- Sky Tablet registry: https://github.com/AndrewLamSingapore/sky-tablet/blob/main/labs/evidence/registry.py
- ORQEVIA evidence product: https://github.com/AndrewLamSingapore/orqevia/blob/main/app/evidence_product.py
- Maxwell CLI: https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/blob/main/maxwell_toolkit/cli.py

Package names are internal candidates; no external registry name ownership, package publication or licensing grant is claimed.
