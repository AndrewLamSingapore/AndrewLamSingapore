# Operational maturity — 4 December 2026

Scope: ten public repositories. Production signing remains parked; historical signed vectors are immutable. This is a bounded source/CI review, not a certification or a full vulnerability, runtime, billing or recovery audit.

## Observed source baseline

| Repository | Inspected revision | Findings / next evidence gate |
| --- | --- | --- |
| AndrewLamSingapore | f936a930b6b9cf7e69b64d083231eefdc1b69654 | Current public profile already distinguishes recorded revenue from savings. Two push workflows succeeded. Keep evidence and status contracts. |
| authority-engine | fce8cba979aab423199ac53aba2bddf78de35405 | Five historical receipt wrappers share public/shared-synthetic-receipt.js; preserve samples. Three push workflows succeeded. Measure production bundle, film delivery, route success and interaction accessibility. |
| orqevia | 0c22edf3e2ebc37e5036e57e90dbe5156e2bd51c | PR #512 merged after four successful candidate workflows. Python 3.12 pinned direct dependencies; baseline Ruff ignores some unused-import/variable checks. Review dynamic imports, optional capability dependencies and startup memory; do not remove protected signing/recovery workflows. |
| velyqua | b676a77e46fb28f6af559175d2edd741ef6d9a08 | Expo/native/web dependency matrix and security overrides; verify all platform builds before pruning. Historical checkpoint 9c224ec remains unavailable per README; exercise restore with disposable records. |
| velyqua-website | 7eb8e7c857f4d5440526fe46ebd78ff1fc902c5b | Homepage no longer imports legacy UnderwaterScene; three and @types/three remain declared. Candidate only: inspect all static/dynamic consumers and archive policy, regenerate lockfile, build and test before removal. Check overlapping Pages and Vercel deployment consumers. |
| the-portal | 192be83268dc72d6f686e3570e3d400fc2df0ec8 | Long explicit verification chain and compatibility checks; measure repeated setup/CI timing and scheduled engine cost before consolidation. Preserve archive/provenance endpoints. |
| living-worlds | aaf25c87c81ae0b135aa0afdf089f037e53bef7b | Extensive serial test chain; measure wall time, failure isolation and fixture state before parallelization. Restore a disposable campaign and verify saved-state integrity. |
| sky-tablet | 0282dd1166621aef59b505a3a533113fdebd0758 | Genesis research and educational experience; only Playwright declared in Node manifest. Keep legacy redirects and historical commerce/cinematic archives. Verify numerical reproducibility and isolated recovery. |
| maxwell-operations-toolkit | 50a07f7d538092b3af882f88ac42c870de801756 | No declared runtime Python dependencies; preserve transparent estimator. Benchmark time and error against reviewed manual estimates; no claimed savings. |
| lam-flask-portfolio | 7b6c4ab82cb4a287ca6caea04215125106c631b | Flask/Flask-SQLAlchemy ranges; confirm deployment environment lock, authenticated guestbook recovery and coursework retention. Do not retire while grading/retention unresolved. |

Prior inventory and 23 dated successful workflow observations: [baseline](PUBLIC-EVIDENCE-BASELINE-20261204.md), [rationalisation](RATIONALISATION-20261204.md). No source dependency or production infrastructure removed by this review.

## P1 — common verification

- Five historical browser fixtures already use the same [six-field verifier](https://github.com/AndrewLamSingapore/authority-engine/blob/fce8cba979aab423199ac53aba2bddf78de35405/public/shared-synthetic-receipt.js); keep original signatures, public keys, artifact bytes and source pins.
- Separate thirteen-field synthetic protocol: [ORQEVIA #512](https://github.com/AndrewLamSingapore/orqevia/pull/512) merged at [0c22edf](https://github.com/AndrewLamSingapore/orqevia/commit/0c22edf3e2ebc37e5036e57e90dbe5156e2bd51c). [Candidate protocol CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47309994472) and [main protocol CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47311311964) succeeded. Explicit clock, pin/grant policy, signature and artifact verification are synthetic-only; strict untrusted transport parsing and durable execution admission remain separate. No production keys or permissions changed.
- Next qualification: compare historical fixtures byte-for-byte before/after any refactor, expand adversarial parity cases, and test every product adapter independently. Do not reinterpret historical receipts as new protocol records.

## P0 completion gates

1. Resolve full locked direct/transitive dependency inventories per runtime; scan for known vulnerabilities and document exceptions; check imports, build tools, dynamic loading and all deployment paths before removal.
2. Profile representative workload CPU, peak RSS, cold start, request p50/p95, build sizes and CI runner minutes at exact revisions. Record workload and environment alongside each measurement.
3. Validate backup restore using isolated disposable data, checksums and functional smoke tests. Record recovery-point and recovery-time measurements; verify deployment rollback identity and smoke tests.
4. Confirm actual consumers, retained records, rollback mechanism and cost before disabling any live infrastructure. Do not dispatch signing workflows.
5. A green CI result is not proof of independent security or end-to-end production reliability.

## P2/P4 — outcome register (proposed measurement, not achieved results)

| Product | Primary measures | Required comparison |
| --- | --- | --- |
| ORQEVIA | task success, unsafe-action rejection, p95 latency, peak RSS | fixed task suite and same hardware/model budget |
| VELYQUA | sensor error, missing/false alert rate, observation repeatability | reference instruments and paired timestamped readings |
| Maxwell | estimate absolute error, time per quote, worker-hours | reviewed manual and actual anonymised jobs |
| THE PORTAL | source support, reproducibility, reviewer agreement | blinded rubric and fixed research questions |
| Genesis | numerical repeatability, falsifiability, independent review | preregistered experiment and independent reproduction |
| Living Worlds | turn success, state continuity, task completion | scripted scenarios plus consenting user tests |
| Authority Engine | route success, p95 load, accessibility, qualified engagement | same test device/network and privacy-respecting measurement |

P3: professional claims must reference reproducible evidence and distinguish education, prototypes, production observations and measured outcomes. LinkedIn editing, executive slides and cinematic publication are not performed by this audit.

All thresholds should be set from measured baselines before claiming improvement. No real-world outcome measured in this pass.
