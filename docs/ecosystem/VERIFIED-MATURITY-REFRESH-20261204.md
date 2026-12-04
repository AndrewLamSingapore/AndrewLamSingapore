# Verified operational maturity refresh — 4 December 2026

This dated record supplements, rather than rewrites, [the original baseline](OPERATIONAL-MATURITY-20261204.md). Evidence covers exact source revisions and synthetic test conditions. Vercel deployments and production signing are explicitly parked. No new product or live runtime integration is asserted.

## Source and security qualification

- ORQEVIA [#513](https://github.com/AndrewLamSingapore/orqevia/pull/513) merged at [37c79a7](https://github.com/AndrewLamSingapore/orqevia/commit/37c79a74affbc6d4e3e96546fe129e880bbecfd5): 52/52 Python/Node cross-language cases and 15/15 Python reference tests; all four candidate and three post-merge workflows passed. [Post-merge reference](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47313342474), [broader CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47313342454). Canonical offline wire verification is now bounded; production transport, durable execution admission and signing are separate.
- [Ten-repository advisory audit](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47313623815): four npm trees (Authority Engine, Portal, Genesis, Living Worlds) reported zero known vulnerabilities at inspected revisions; ORQEVIA queried 55 locked PyPI package/version pairs with zero matches. Maxwell has no declared root runtime dependencies; profile root boundary checked; Flask initial scan assessed one pin; subsequent isolated resolution found zero known advisory matches across 11 container and 15 development packages. Actual deployed package inventory is still unverified. Two audit jobs failed on known advisories, not scanner failure: VELYQUA app 7 (1 critical, 1 high, 4 moderate, 1 low), website 2 (1 high, 1 moderate).
- [Isolated remediation](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47313957693): VELYQUA app candidate 7 to 3 moderate findings, 29 test files passed, 0 critical/high/low. No target repository merge or deployment. Website candidate build passed but 2 findings persisted. Artifact candidates are not releases; no forced Expo downgrade. Further [scoped override qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47314650782) produced a zero-known-advisory VELYQUA application candidate using minimatch 11.0.8 under @expo/fingerprint, preserving Expo 57; all 29 test files, web and iOS exports passed. Website PostCSS scoped override retained two known findings despite 16 passing browser tests, so it is rejected as a security release. Explicit Next 16.5.0 compatibility qualification is staged separately, not assumed successful.
- [Website #33](https://github.com/AndrewLamSingapore/velyqua-website/pull/33): 150 to 142 locked packages (excluding root), CI and E2E passed; original renderer preserved in history. Merge and deployment parked; production still uses older source. The candidate is not a claim of improved page latency.

## Reproducible operational baseline

| Product | Verified observation | Limitation |
| --- | --- | --- |
| ORQEVIA | 45/45 synthetic verifier correctness cases, 4,500 timed operations; valid p50 235.3725 microseconds, p95 369.536 microseconds; peak process RSS 33,668 KiB. Python 3.12.16 x86-64 runner. | Not AI inference, production transport or startup latency. |
| Maxwell | 288/288 exact rational-arithmetic comparisons, 21 unit/CLI tests, 20,160 timed estimator calls; median of seven batch means 6.47084 microseconds; peak traced Python allocation 1,512 bytes. Python 3.12.16, x86-64 CI runner, demo policy. | Not end-user latency, process RSS, quotation field accuracy, cost savings or commercial approval. |
| Genesis | 7/7 operations tests passed; public seed SQLite backup and restore, integrity and no-overwrite checks. | No live production database or scientific validation. |
| Living Worlds | Independent disposable PostgreSQL restore: 311,387-byte and 278,024-byte synthetic backups; state, migration ledger and RLS retained. | No private production data recovery or user experience study. |
| Flask Portfolio | 21 regression tests passed and SQLite record persisted after container recreation. | Persistence is not off-host backup restoration; deployed dependencies not yet locked. |
| VELYQUA | Warning priority and guest persistence browser regressions passed. | No physical sensor accuracy or reference-instrument comparison. |
| THE PORTAL | Disposable PostgreSQL admission and authorization regressions passed. | Not independent research quality or real-world outcomes. |
| Authority Engine | Dated locked dependency audit returned zero known vulnerabilities at inspected revision. | Not a comprehensive security review, uptime or engagement measurement. |

Evidence: [ORQEVIA benchmark](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47314862623), [Maxwell benchmark](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47313957693), [Genesis](https://github.com/AndrewLamSingapore/sky-tablet/actions/runs/47246857070), [Living Worlds](https://github.com/AndrewLamSingapore/living-worlds/actions/runs/47246845065), [Flask](https://github.com/AndrewLamSingapore/lam-flask-portfolio/actions/runs/47246834644), [VELYQUA](https://github.com/AndrewLamSingapore/velyqua/actions/runs/47246767551), [Portal](https://github.com/AndrewLamSingapore/the-portal/actions/runs/47246784957), [Authority Engine](https://github.com/AndrewLamSingapore/authority-engine/actions/runs/47309559161).

## Professional positioning — evidence-bounded draft copy

Human-directed AI and operational engineering: combining logistics experience with reproducible software, transparent decision support and responsible technical experimentation. The portfolio includes seven independent product and research initiatives, with public evidence spanning deterministic verification, isolated database recovery and synthetic performance baselines. Commercial outcomes, scientific validation and independent production assurance are evaluated separately. AI-assisted development is not a claim of unaided authorship.

This draft is for future synchronized About Me, LinkedIn, presentation and cinematic review. It is not a claim that those channels have been edited.

## Outstanding completion gates

Qualify and stage the clean VELYQUA application candidate; resolve remaining website npm advisories without bypassing build or browser gates; verify source and platform compatibility; compare exact Flask resolved package inventory against deployed environment, complete source vulnerability review, establish product-specific accuracy and resource baselines, perform authorized live recovery qualification, and obtain external/physical validation. Preserve existing signed evidence. No deployment or production signing until their separate release authorization.
