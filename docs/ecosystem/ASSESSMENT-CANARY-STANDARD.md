# Ecosystem assessment and canary standard — v1

Status: published engineering standard; partial reference enforcement only, not estate-wide activation. Scope: all ten owned repositories, including historical coursework for read-only assessment only. Date: 2026-12-13 (SGT). This document neither releases software nor authorizes production writes, traffic, spending or credential access.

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

1. Direct default-branch retrieval on 2026-12-13 found TECHNICAL_ASSESSMENT.md in nine of ten repositories. [VELYQUA #166](https://github.com/AndrewLamSingapore/velyqua/pull/166) is open; the subsequent 2026-12-13 review reported mergeable source and successful Quality/STATUS checks, but a failing Vercel build-rate status. Preserve its assessment and require normal checks. Do not open a competing assessment or bypass protection.
2. ORQEVIA already implements [operational canary interpretation](https://github.com/AndrewLamSingapore/orqevia/blob/main/app/observability_health.py), [host collector](https://github.com/AndrewLamSingapore/orqevia/blob/main/scripts/collect_operational_health.py), [Lens probe](https://github.com/AndrewLamSingapore/orqevia/blob/main/scripts/lens_live_canary.py) and [canonical CI](https://github.com/AndrewLamSingapore/orqevia/blob/main/.github/workflows/ci.yml). The host collector is Windows-specific; preserve edge support and qualify a portable adapter through the existing cloud work. The existing canary reader uses 1200-second freshness; that is a scoped policy, not a universal TTL.
3. The profile's four archived ORQEVIA qualification workflows (independent runtime, persistent private canary, isolated infrastructure and integrated infrastructure) targeted the frozen 9 December candidate, not current ORQEVIA. They and their duplicate Debian-based runtime recipe/probes are retired from active execution by Owner direction. [Immutable workflow and probe source](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/1354fd6f48a3f4ca8912e2970b02f825777bdac7) and original Actions receipts remain historical evidence. Use the [owning ORQEVIA runtime candidate](https://github.com/AndrewLamSingapore/orqevia/pull/851) and owning qualification workflows for fresh evidence; this does not establish replacement private runtime, DB migration or physical-host acceptance.
4. Reconcile each owning CI job against the matrix; reuse equivalent existing tests even where the word canary is absent. Add only the missing atomic negative or positive probe and bind it to the existing required CI/release gate. Do not copy ORQEVIA runtime code across products. Current per-repository coverage and execution are not established by keyword search.
5. Integrate authenticated receipts with the existing portfolio qualification path, prove negative cases (stale, forged, duplicate, wrong revision, unavailable check, regression, unknown recovery) before positive review-ready. Existing release holds, archived coursework boundaries and required CI remain unchanged.
6. Close only with exact revision-linked receipts for every applicable check, independent isolated reproduction, scoped runtime evidence where authorized, and verified recovery. If runtime access or checks are unavailable, record UNKNOWN/HOLD; no claim of ecosystem-wide live qualification.

Related: [technical assessment registry](../../TECHNICAL_ASSESSMENT.md), [dated independent qualification](INDEPENDENT-QUALIFICATION-20261209.md), [controlled release register](../qualification/controlled-release-register-20261209.md), [ORQEVIA operational acceptance #557](https://github.com/AndrewLamSingapore/orqevia/issues/557), [portfolio qualification #100](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/100). Existing release hold is preserved until explicit release authorization or documented recovery per the owning policy.

## Existing workflow reuse — 2026-12-13 audit

The following owning workflow files were directly inspected. These are source-level mappings, not new execution receipts, independently authenticated branch-protection inventories or proof of every required negative case. Do not add a second workflow solely to rename these checks as canaries.

| Repository | Existing candidate qualification entry point | Remaining boundary |
| --- | --- | --- |
| orqevia | [Canonical CI](https://github.com/AndrewLamSingapore/orqevia/blob/main/.github/workflows/ci.yml): portfolio contracts, offline security, recovery, PWA, tooling, browser assurance | [PR #802](https://github.com/AndrewLamSingapore/orqevia/pull/802) merged; reference policy still consumes normalized evidence; private runtime and cloud portability separate |
| velyqua | [Quality](https://github.com/AndrewLamSingapore/velyqua/blob/main/.github/workflows/quality.yml): verify, aquatic CLI, local warning handoff and persistence | Assessment PR #166 blocked by Vercel rate limit; current live sensor and decision acceptance separate |
| authority-engine | [Quality](https://github.com/AndrewLamSingapore/authority-engine/blob/main/.github/workflows/quality.yml): security audit, policy tests, synthetic evidence boundary, build | Independently bind published-only browser evidence to candidate and production revisions |
| the-portal | [Quality](https://github.com/AndrewLamSingapore/the-portal/blob/main/.github/workflows/quality.yml): verify, disposable PostgreSQL, PRIME authorization, retired endpoint denial and browser tests | Verify exact candidate evidence; production smoke is not candidate proof |
| living-worlds | [Quality](https://github.com/AndrewLamSingapore/living-worlds/blob/main/.github/workflows/quality.yml): policy, fresh commissioning, restore, isolated auth and gameplay | Verify revision and recovery target; hosted acceptance separate |
| sky-tablet | [Genesis engineering](https://github.com/AndrewLamSingapore/sky-tablet/blob/main/.github/workflows/genesis-engineering.yml): lab regressions, recovery receipt, static and isolated container tests | Workflow is PR/manual scoped; hosted and scientific claims remain separate |
| velyqua-website | [CI](https://github.com/AndrewLamSingapore/velyqua-website/blob/main/.github/workflows/ci.yml) and [E2E](https://github.com/AndrewLamSingapore/velyqua-website/blob/main/.github/workflows/e2e.yml): build-controller, static export, browser tests | Both build static export: candidate consolidation only after required-check ownership and equivalent coverage proven |
| maxwell-operations-toolkit | [Python tests](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/blob/main/.github/workflows/tests.yml), [public UI](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/blob/main/.github/workflows/public-ui-acceptance.yml) | Browser workflow is path scoped; CLI and UI evidence remain distinct |
| lam-flask-portfolio | [Docker smoke](https://github.com/AndrewLamSingapore/lam-flask-portfolio/blob/main/.github/workflows/docker-smoke.yml): isolated wheels, pytest, SQLite recovery, non-root runtime and persistent fixtures | Historical coursework preservation; no live writes or modifications |
| AndrewLamSingapore | [CI](../../.github/workflows/ci.yml) and [independent reproduction](../../.github/workflows/independent-public-reproduction.yml) | Independent reproduction uses pinned historical commits; do not attribute its results to current main |

Confirmed redundancy candidate: VELYQUA Website builds a static export in both CI and E2E. Keep both checks until the required-status policy, exact revision, environments and distinct assertions have been compared. No source deletion is justified merely by repeated commands: independent reproduction and owning CI are separate trust boundaries.

The ORQEVIA [freshness remediation PR #803](https://github.com/AndrewLamSingapore/orqevia/pull/803) proposes preserving original provider completion time and rejecting stale, missing or future-dated checks. Until merged and independently qualified, treat this as candidate source only. The current reference never grants publication authority.
