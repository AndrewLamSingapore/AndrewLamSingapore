# Ecosystem controlled release register — 2026-12-09

**HOLD: no product pushes, deployment requests, promotion, billing changes or private runtime modifications until owner release instruction or confirmed quota recovery.** Source branch heads and named PR states verified via GitHub on 9 December 2026. Deployment IDs below are last-known prior observations, not fresh Vercel lookups or tested rollback guarantees. Qualification evidence is isolated, not deployed. Do not treat this register as release authorization.

| Product | Verified main SHA | Candidate or staged evidence | Last-known production rollback reference |
|---|---|---|---|
| Authority Engine | 67e0930e2ec99dea3f4b72a07939aa6c58b9d00d | Public browser run 48125167596. Studio clean lock candidate run 48209531369; build passed, actual Studio browser regression pending. | dpl_B4dis9JYBrqFvsGpKH6sHwkS8ECf |
| ORQEVIA | 88ac6388a82a93efa8c4129098c3c1175bd27664 | Integrated five-file patch artifact 16241119864, run 48215576827; PostgreSQL/TLS requalification #124 pending. | No confirmed usable production deployment; prior production canceled. Establish rollback before any activation. |
| VELYQUA app | b84c5b32f8a1d3fdad18e196d1e3494cf562f711 | Held PR 161 d7c7303b6c5110b856abfb41aef367e8a19d2eef; original quality failed; isolated offline correction run 48208348796 and dependency candidate run 48209531369 passed. Combine and requalify exact resulting source. | dpl_DQNw8gBJSfk7TqcLh5jergqVfsNR |
| VELYQUA website | 35e382a3fc79debd8f18c5450d8d0a8f2fd105f7 | Held PR 41 f11fa0940b031508e5f14ed8aa2c62b6fc206a04, candidate nonce/22 browser checks passed; hosted acceptance pending. | dpl_2g11UgJsz3sZD5QSx15zwpf6TaPF |
| The Portal | b526b929da5aea01abf7ba9f2603d9f6c31f0fd8 | Isolated rendering candidates runs 48214079815 and 48214851678; combine exact patches, re-run product suite; remaining HTML and navigation review. | dpl_BZmC1moJVWGYXp62ATh2bLgdXttr |
| Living Worlds | f0197c3ece60123a4fdc437f8ffc1c5d68878350 | Held PR 104 0167662cda79d0edf9b740a5eae31aef2e64f4aa; quality/status passed; homepage CSP compatibility still outstanding. | dpl_sPdRWxYbyLoV5PkVbWj6P8a9u8br |
| Sky Tablet | 8762da2346e1b963704dc9c321ea1b9e521d8cb1 | PR 54 already merged, browser candidate accepted. Production revision reconciliation pending. | dpl_GuTJv8Pom5z381em9TNEQ8aj4JuS (prior source 53bebe5b19b115a7f81af6308ba0bba91ee7344f) |
| Maxwell | 9c60b839cabdd2a704a27c5a850a8a4755affe43 | Prior candidate 48/48; confirm current public revision and regression before release. | dpl_B1Yx5jTz1dnVYE1m9kSm3UigQ481 |

## Qualification gates before release

1. Confirm quota/permission and current production aliases, deployment IDs, source revisions, rollback eligibility and settings without mutation. Capture exact baseline. Do not assume last-known ID still exists or is eligible. If absent, stop affected release.
2. Consolidate staged patches only against verified source pins. For every candidate require exact reviewed diff, reproducible build, dependency audit, affected functional/security tests, independent anonymous browser acceptance where applicable. Fail closed on unreviewed changes. Do not merge a held failed PR until corrected. Archive essential patch/lock evidence in durable reviewed source before CI artifact expiration (14 days).
3. Review unresolved security observations and 4 navigation cases; no confirmed critical/high vulnerabilities left unresolved. Physical-device and real runtime acceptance remain outstanding. Do not claim complete certification.
4. After release hold lifts, release one qualified product at a time. Prefer source-preserving controlled preview where available and within quota; avoid unnecessary deployments. Verify successful exact commit/build, headers, anonymous navigation and health, production alias and source provenance. Do not submit live forms or call providers as part of public audit.
5. On failed release acceptance, stop further rollout. Use independently validated prior deployment only if eligible and compatible with runtime/database state. For data/schema changes, require compatible migration and tested restoration; don't blindly revert database. Recheck health and public behavior after rollback. No paid upgrades.
6. ORQEVIA separately requires authorized runtime/environment, credentials, tenant boundaries, data backup/restore and verified fail-closed ingress. Disposable results do not authorize public gateway/provider activation. The candidate's 16-worker p95 remains above proposed 100ms; concurrency limits and real transport/load qualification outstanding.
7. Coursework lam-flask-portfolio remains explicitly excluded and untouched.

Public release claims must distinguish source, preview, qualified disposable fixture and live production. Evidence index: [master register](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/100).
