# Ten-repository rationalisation — 4 December 2026

Owner direction: defer ORQEVIA production signing and continue consolidation. No key provisioning, signer invocation, live permissions or financial authority is part of this work. Existing protected signing infrastructure is retained unchanged; the deferral is a work-plan decision, not a claim that external credentials are revoked. Synthetic verification is retained. The common protocol reference [#511](https://github.com/AndrewLamSingapore/orqevia/pull/511) merged after four successful engineering gates.

## Inventory and dispositions

Read-only recursive Git tree inventory and open-PR sweep of ten active repositories; all trees returned untruncated. Counts are tracked blobs and workflow files, not active services or running jobs. Selected potentially redundant files and workflows were inspected directly; this is a first-pass rationalisation, not an exhaustive dependency graph, vulnerability assessment, billing audit or proof of unused runtime resources.

| Repository | Observed main | Blobs | Workflows | Disposition |
| --- | --- | ---: | ---: | --- |
| authority-engine | [a893649](https://github.com/AndrewLamSingapore/authority-engine/commit/a89364941c657baf9082a6e316a2775f70552803) | 239 | 5 | Keep quality, browser and profile consistency checks; #187 consolidates obsolete public announcements. |
| AndrewLamSingapore | [79b349d](https://github.com/AndrewLamSingapore/AndrewLamSingapore/commit/79b349d0b51b0e0a4cac3b500ff9d97324c6f8f4) | 40 | 4 | Keep portfolio contract, status and ecosystem audit workflows. Supersede #60 with updated 76/76 evidence. |
| orqevia | [ea66e8c](https://github.com/AndrewLamSingapore/orqevia/commit/ea66e8c856eadbfd56c41b89fccb5ef1550d2227) | 2023 | 23 | Production signing parked. Dated manual initialization workflows and protected signer require dependency/authority review; retain, do not dispatch. Preserve historical receipts, tests and recovery paths. |
| velyqua | [b676a77](https://github.com/AndrewLamSingapore/velyqua/commit/b676a77e46fb28f6af559175d2edd741ef6d9a08) | 221 | 2 | Quality/status checks retained. No filename-level legacy candidates identified. |
| velyqua-website | [7eb8e7c](https://github.com/AndrewLamSingapore/velyqua-website/commit/7eb8e7c857f4d5440526fe46ebd78ff1fc902c5b) | 54 | 4 | GitHub Pages preview and manual Vercel deployment coexist; verify consumers, deployment ownership and recovery needs before disabling either. |
| the-portal | [192be83](https://github.com/AndrewLamSingapore/the-portal/commit/192be83268dc72d6f686e3570e3d400fc2df0ec8) | 265 | 6 | Archive API is not presumed obsolete; retired PRIME route tests protect compatibility. Review engine-tick and grounding-query consumers before retirement. |
| living-worlds | [aaf25c8](https://github.com/AndrewLamSingapore/living-worlds/commit/aaf25c87c81ae0b135aa0afdf089f037e53bef7b) | 221 | 2 | Keep regression and status checks; no filename-level legacy candidates identified. |
| sky-tablet | [0282dd1](https://github.com/AndrewLamSingapore/sky-tablet/commit/0282dd1166621aef59b505a3a533113fdebd0758) | 131 | 5 | Retain legacy-scene.js: forwards historical bookmarks to heritage.html and is required by Sky Tablet CI. Archive Bicep name alone does not prove obsolescence. |
| maxwell-operations-toolkit | [50a07f7](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/commit/50a07f7d538092b3af882f88ac42c870de801756) | 15 | 1 | Retain Python tests; no filename-level legacy candidates identified. |
| lam-flask-portfolio | [7b6c4ab](https://github.com/AndrewLamSingapore/lam-flask-portfolio/commit/7b6c4abb82cb4a287ca6caea04215125106c631b) | 29 | 1 | Retain Docker smoke check; PythonAnywhere deployed revision not independently established. |

## Safe retirement policy

- Consolidate genuinely superseded announcements into [the Verification Centre](https://authority-engine-app.vercel.app/verification-centre.html).
- Retain original audit logs, cryptographic vectors, compatibility redirects, security checks and recovery references. Historical is not synonymous with unnecessary.
- Do not delete a workflow merely because its filename contains a date; confirm its callers, branch protection and recovery usage. The existing ORQEVIA verifier signer is a reusable protected boundary, not a new signing task.
- Before removing live infrastructure, establish consumers, current deployment identity, dependency graph, rollback and cost impact. Production access remains a separate boundary.

## Observed public evidence

[76/76 production checks](https://github.com/AndrewLamSingapore/authority-engine/actions/runs/47303270213) on revision a893649, including four configurations of the five-link centre and Living Worlds receipt verification. Earlier 40/40, 52/52, 68/68 and candidate observations remain historical evidence, not continuous uptime. [Five-domain register](VERIFICATION-REGISTER.md).
