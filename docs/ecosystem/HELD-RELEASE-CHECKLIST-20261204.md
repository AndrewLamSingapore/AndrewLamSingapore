# Coordinated held-release checklist — 4 December 2026

Status: planning and source qualification only. No authority to lift the existing Vercel or production signing holds is implied by this document. Owning repositories remain canonical; this is an evidence/custody checklist, not a second runtime status authority. [ORQEVIA STATUS](https://github.com/AndrewLamSingapore/orqevia/blob/main/STATUS.md).

## Release units and exact inputs

| Unit | Owning base | Candidate and evidence |
| --- | --- | --- |
| VELYQUA app | b676a77e46fb28f6af559175d2edd741ef6d9a08 | [Dependency bundle](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/velyqua/2026-12-04/) and [thermal safeguards](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/velyqua/thermal-boundaries/); [dependency qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47314650782), [combined thermal qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47317584986). |
| VELYQUA website | main 7eb8e7c857f4d5440526fe46ebd78ff1fc902c5b; retirement PR head debeebb601b4d906d2488b14ca8e4550266648fd | [Complete framework patch](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/velyqua-website/2026-12-04/); [PR 33](https://github.com/AndrewLamSingapore/velyqua-website/pull/33), [framework qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47315587970). |
| Maxwell | 50a07f7d538092b3af882f88ac42c870de801756 | [Bounded policy source and tests](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/maxwell/policy-boundaries/); [qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47318412320). |
| THE PORTAL | 192be83268dc72d6f686e3570e3d400fc2df0ec8 | [Retrieval source](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/the-portal/retrieval-allocation/); [qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47319066416). |
| Living Worlds | aaf25c87c81ae0b135aa0afdf089f037e53bef7b | [Tabletop service and regression tests](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/living-worlds/request-boundaries/); [qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47320287697). |
| Authority Engine | fce8cba979aab423199ac53aba2bddf78de35405 | [Evidence and deferred preview candidate](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/authority-engine/evidence-loading/); [PR 77](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/77); first browser setup failed on Ubuntu 26.04, Ubuntu 24.04 rerun required. |
| ORQEVIA | d2a55511fcc7ef8dc51128b33e108b3c425b9a6f | [Registry PR 514](https://github.com/AndrewLamSingapore/orqevia/pull/514) merged after three successful candidate workflows; exact main regression and host acceptance separate. |

Genesis retains the original astronomical model; no candidate to release. Flask's dependency resolution is exploratory; verify deployment inventory and coursework constraints before changes. Do not retire compatibility shims or signed historical records without a separate migration.

## Required sequence after deployment hold is lifted

1. Re-observe source heads, actual deployment revisions, project quotas, current advisories, rollback eligibility and environment configuration. If any source or dependency drifts, rebase and requalify. Never overwrite unrelated work.
2. Prioritize VELYQUA app and website dependency remediation. Apply app manifest/lock together, plus thermal files, into the owning repository; run full verify, browser, export, advisory checks. Apply the website complete patch to the exact PR 33 head and combine the retirement and framework changes in one reviewed release. Retain hero artwork. Do not merge retirement as a separate deployment merely to close a PR.
3. Apply Maxwell estimator and tests, Portal retrieval and benchmark files, Living Worlds service and new tests to their owning repositories, one release unit at a time. Integrate the new Living Worlds test into normal CI rather than leaving it isolated. Repeat respective test suites, scoped performance and security checks. Edge service deployment is a separate Supabase operation requiring verified target and rollback; a Vercel deploy alone does not activate it.
4. Apply Authority Engine candidate only after browser acceptance passes. Reconcile current public claims against owning source and actual published versions; preserve approved film, real operating evidence and credentials. Refresh professional publications using dated, scoped evidence, not projected release status.
5. For each release unit, record candidate commit, complete green gate runs, actual preview revision, pre-release production revision and working rollback route. Capture non-destructive recovery verification as applicable. Release one unit at a time; stop on failed gates, unknown target or degraded health. Verify live read-only routes and relevant user journeys; avoid real user mutations. Record actual deployment ID and observed revision separately from Git merge.
6. Production signing remains parked independently of Vercel. Preserve original signatures, historical evidence, keys, user data and permissions. Do not activate any new execution/financial authority.

## Explicitly not complete

Live runtime verification, production rollback rehearsal, physical aquatic calibration, commercial outcome validation, scientific peer review, LinkedIn and executive deck publication are not established by this checklist. The isolated candidates demonstrate only their documented test scope.


Historical custody note: the Authority Engine, Maxwell, THE PORTAL and Living Worlds candidate copies were verified byte-identical to their merged owning source and retired from the active profile tree. The links above are pinned to the historical archive. VELYQUA release custody remains active; this is not a runtime release claim.
