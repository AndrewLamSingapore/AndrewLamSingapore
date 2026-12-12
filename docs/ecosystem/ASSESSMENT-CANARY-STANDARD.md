# Ecosystem assessment and canary standard — candidate v1

Status: proposed, not activated. Scope: all ten owned repositories, including historical coursework for read-only assessment only. Date: 2026-12-13 (SGT). This document neither releases software nor authorizes production writes, traffic, spending or credential access.

## Single ownership, no additional runtime service

Use each repository's existing TECHNICAL_ASSESSMENT.md, owning CI and functional tests. Extend the existing portfolio release preflight/qualification evaluator in ORQEVIA only where evidence binding is missing. The profile repository owns the cross-repository evidence register; product owners own test meaning and runtime controls. Do not add a duplicate scheduler, agent, database, dashboard, monitoring service or a second decision engine. The [existing ORQEVIA portfolio qualification reference](https://github.com/AndrewLamSingapore/orqevia/blob/main/docs/portfolio-release-qualification-reference.md) returns unsigned review decisions, not release authorization. Its authenticated inventory and evidence boundaries must remain intact.

## Assessment, audit and canary are distinct

* Assess before change: record scope, exact base and candidate commit, critical invariants, risk, existing controls, baseline, planned thresholds and rollback compatibility.
* Audit: review actual source/diff, dependency and security boundaries, independent negative fixtures, provenance and missing evidence. A self-reported PASS is not independently trusted.
* Canary: execute a bounded representative probe in disposable or explicitly authorized preview scope. Observe correctness and failure paths against an independent oracle and stable baseline where available. Live observation is separate from candidate canary; no traffic splitting is required for static or offline products.
* Decide: deterministic HOLD on required FAIL, UNKNOWN, missing, stale, mismatched or untrusted evidence. NOT_APPLICABLE is valid only for explicitly reviewed scope exclusions. REVIEW_READY is not deployment permission. No automatic promotion from a single smoke check.

## Repository-specific minimum coverage

| Repository | Assessment/source evidence | Candidate canary (synthetic, no production writes) |
| --- | --- | --- |
| orqevia | Existing assessment, canonical CI, operational observations, resource and release controls | Existing Lens synthetic flow, auth denial, inference oracle/abstention, agent boundary, queue admission and resource limit, persistence/restart and rollback checks; run cloud and local scopes independently |
| velyqua | Resolve existing assessment PR #166 on current base; owning Quality, dependency and decision tests | Synthetic known sensor data, missing/stale/out-of-range readings, conservative warning, no automatic live actuation |
| authority-engine | Existing assessment, published-only data policy, build and evidence tests | Anonymous published-only view, draft denial, source revision, evidence rendering and error fallback |
| the-portal | Existing assessment and verify workflow | Read-only fixture transaction verification including malformed/mismatched evidence, navigation and startup; no chain writes |
| living-worlds | Existing assessment and source/production smoke distinction | Deterministic isolated guest/session continuity, state recovery, tenant boundaries and browser journey; no live database migration |
| sky-tablet | Existing assessment, source CI and browser evidence | Known scientific fixtures, numerical bounds/invalid inputs, evidence provenance and representative navigation |
| velyqua-website | Existing assessment and E2E tests | Clean build, content/links, accessibility and browser-local exercise, no live submission |
| maxwell-operations-toolkit | Existing assessment and Python tests | Known synthetic input/output, invalid input rejection and explicit illustrative rate assumptions |
| lam-flask-portfolio | Existing historical coursework assessment | Read-only source assessment and disposable test DB only, external to the preserved submission; historical deployed site excluded from active release. Do not modify coursework or hosting |
| AndrewLamSingapore | Existing assessment registry and portfolio reproduction workflows | Required assessment links and revision/evidence consistency, no invented maturity or runtime claim |

The matrix defines required engineering intent, not an assertion that any newly specified probe is already implemented or has passed.

## Evidence contract and fail-closed decision

Use the owning existing receipt format; adapt rather than introduce a parallel store. At the portfolio boundary record repository, exact candidate SHA and artifact digest where relevant, environment and scope (source/isolated/preview/live), check identity, result, original UTC observation time, expected baseline/threshold and observed metric, evidence link and authenticated provenance. Do not publish secrets, prompts, tenant data or raw private logs. Retain failed evidence; a rerun is a new observation. Reject duplicate or missing required check identities, stale observations, unknown status, SHA/artifact/environment mismatch and unauthenticated provenance. Freshness budgets and thresholds must be fixed in reviewed policy before observing results; do not backfit a passing threshold. A CI run from a different commit does not qualify this one.

Before authorized live promotion require exact reviewed build, required checks, applicable canary and known compatible recovery target. Stop on regression, bound concurrency/time/resources and isolate affected candidate. Rollback only if recovery identity and data compatibility are verified; otherwise hold and escalate. Never blindly reverse migrations or trigger production actions from untrusted PR code. Read-only token, pinned dependencies, no production secrets in PR jobs, no uncontrolled network or paid model calls. Reuse platform controls and protect required checks; do not waive them.

## Audit findings and ordered remediation

1. Direct default-branch retrieval on 2026-12-13 found TECHNICAL_ASSESSMENT.md in nine of ten repositories. [VELYQUA #166](https://github.com/AndrewLamSingapore/velyqua/pull/166) is open and reported not mergeable; reconcile current base, preserve its assessment and require normal checks. Do not open a competing assessment or bypass protection.
2. ORQEVIA already implements [operational canary interpretation](https://github.com/AndrewLamSingapore/orqevia/blob/main/app/observability_health.py), [host collector](https://github.com/AndrewLamSingapore/orqevia/blob/main/scripts/collect_operational_health.py), [Lens probe](https://github.com/AndrewLamSingapore/orqevia/blob/main/scripts/lens_live_canary.py) and [canonical CI](https://github.com/AndrewLamSingapore/orqevia/blob/main/.github/workflows/ci.yml). The host collector is Windows-specific; preserve edge support and qualify a portable adapter through the existing cloud work. The existing canary reader uses 1200-second freshness; that is a scoped policy, not a universal TTL.
3. The profile already owns [persistent private canary qualification](../../.github/workflows/orqevia-persistent-private-canary.yml) for an archived pinned ORQEVIA candidate; a historical run cannot establish current main or private runtime health.
4. Reconcile each owning CI job against the matrix; reuse equivalent existing tests even where the word canary is absent. Add only the missing atomic negative or positive probe and bind it to the existing required CI/release gate. Do not copy ORQEVIA runtime code across products. Current per-repository coverage and execution are not established by keyword search.
5. Integrate authenticated receipts with the existing portfolio qualification path, prove negative cases (stale, forged, duplicate, wrong revision, unavailable check, regression, unknown recovery) before positive review-ready. Existing release holds, archived coursework boundaries and required CI remain unchanged.
6. Close only with exact revision-linked receipts for every applicable check, independent isolated reproduction, scoped runtime evidence where authorized, and verified recovery. If runtime access or checks are unavailable, record UNKNOWN/HOLD; no claim of ecosystem-wide live qualification.

Related: [technical assessment registry](../../TECHNICAL_ASSESSMENT.md), [dated independent qualification](INDEPENDENT-QUALIFICATION-20261209.md), [controlled release register](../qualification/controlled-release-register-20261209.md), [ORQEVIA operational acceptance #557](https://github.com/AndrewLamSingapore/orqevia/issues/557), [portfolio qualification #100](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/100). Existing release hold is preserved until explicit release authorization or documented recovery per the owning policy.
