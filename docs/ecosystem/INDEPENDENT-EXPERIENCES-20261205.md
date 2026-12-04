# Independent experiences — source acceptance register (5 December 2026)

Each project owns its code, data, runtime and release gates. The experiments below are scoped, not certification of whole-system independence. No requirement for ChatGPT, Claude or another commercial AI assistant is introduced by these local exercises. Optional model modes, historical AI-assisted development and hosting portability remain distinct.

## Visitor entry points and implementation evidence

| Owning repository | Existing public entry point | Independent experience / candidate | Recorded state at this checkpoint |
| --- | --- | --- | --- |
| [Authority Engine](https://github.com/AndrewLamSingapore/authority-engine) | [Verification Centre](https://authority-engine-app.vercel.app/verification-centre.html) | [PR #194](https://github.com/AndrewLamSingapore/authority-engine/pull/194): deterministic policy lab, 262,144-state check | Merged; source revision `8e2a9d4e70a909d142123b9345696ae6f8ea9227`; new deployment not verified |
| [Maxwell](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit) | [Standalone workload lab](https://maxwell-operations-toolkit.vercel.app/workload.html) | [PR #15](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/pull/15): 48 Python parity scenarios | Merged; [post-merge CI](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/actions/runs/47393136906) passed and Vercel reported success; direct live interaction not independently observed |
| [THE PORTAL](https://github.com/AndrewLamSingapore/the-portal) | [Discovery](https://the-portal-ten.vercel.app/) | [PR #158](https://github.com/AndrewLamSingapore/the-portal/pull/158): local heuristic discovery, no model or archive retrieval | [Revised quality CI](https://github.com/AndrewLamSingapore/the-portal/actions/runs/47393743259) passed; source candidate |
| [ORQEVIA](https://github.com/AndrewLamSingapore/orqevia) | [Public walkthrough](https://authority-engine-app.vercel.app/orqevia) | [PR #516](https://github.com/AndrewLamSingapore/orqevia/pull/516): disposable local evidence SDK execution and tamper check | Merged at `cadd0440c468b1c424d7d9a2cbb6ba7b471736fb`; [pre-merge CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47395526795) passed after targeted retry; [post-merge CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47397281424) passed; private workspace stays protected |
| [VELYQUA](https://github.com/AndrewLamSingapore/velyqua) | [Aquarium app](https://velyqua.vercel.app/) | [PR #146](https://github.com/AndrewLamSingapore/velyqua/pull/146): local synthetic decision-rule lab | [Corrected quality CI](https://github.com/AndrewLamSingapore/velyqua/actions/runs/47395400209) passed; source candidate |
| [Living Worlds](https://github.com/AndrewLamSingapore/living-worlds) | [Existing no-save practice](https://living-worlds-andrew-lam-singapore.vercel.app/tabletop/practice) | [PR #99](https://github.com/AndrewLamSingapore/living-worlds/pull/99): opt-in device-local action journal and deterministic replay | [Quality CI](https://github.com/AndrewLamSingapore/living-worlds/actions/runs/47395844361) passed; source candidate |
| [Sky Tablet](https://github.com/AndrewLamSingapore/sky-tablet) | [Geometry experiment](https://sky-tablet.vercel.app/#lab) | [PR #51](https://github.com/AndrewLamSingapore/sky-tablet/pull/51): fitted-scale controls and Python parity | [Corrected CI](https://github.com/AndrewLamSingapore/sky-tablet/actions/runs/47397088675), [engineering validation](https://github.com/AndrewLamSingapore/sky-tablet/actions/runs/47397088750) and [browser regression](https://github.com/AndrewLamSingapore/sky-tablet/actions/runs/47397088758) passed; source candidate |
| [VELYQUA Website](https://github.com/AndrewLamSingapore/velyqua-website) | [Marketing site](https://velyqua-website.vercel.app/) | [PR #34](https://github.com/AndrewLamSingapore/velyqua-website/pull/34): fictional observation coverage | [CI](https://github.com/AndrewLamSingapore/velyqua-website/actions/runs/47396436606) and [E2E](https://github.com/AndrewLamSingapore/velyqua-website/actions/runs/47396436818) passed; source candidate |
| [Flask Portfolio](https://github.com/AndrewLamSingapore/lam-flask-portfolio) | [Coursework portfolio](https://lamportfolio.pythonanywhere.com/) | [PR #12](https://github.com/AndrewLamSingapore/lam-flask-portfolio/pull/12): disposable in-memory SQLite transactions | [Corrected Docker CI](https://github.com/AndrewLamSingapore/lam-flask-portfolio/actions/runs/47397221978) passed; keep submitted coursework and PythonAnywhere deployment unchanged until separately qualified |
| [GitHub profile](https://github.com/AndrewLamSingapore) | [Repository directory](https://github.com/AndrewLamSingapore?tab=repositories) | This register and public entry points | Documentation; not an executable product |

## Reproduce locally

Use the owning repository's reviewed revision or candidate branch from the linked pull request, and a disposable checkout. Do not copy production credentials.

- Authority Engine: `npm ci && npm run test:authority`; build and preview per its README.
- Maxwell: `python -m unittest discover -s tests -v`; serve `public/` via Python and open `/workload.html`.
- THE PORTAL: `node --test tests/local-discovery.test.js`; serve the checkout and open `/local-discovery.html`.
- ORQEVIA: `python -m unittest discover -s tests -p test_public_execution_lab.py -v`; `python -m scripts.public_execution_lab --serve` on loopback only.
- VELYQUA: `npm ci && npm run verify`; use the synthetic lab in its public walkthrough, never real tank records.
- Living Worlds: `node --test tests/tabletop-saved-practice.test.mjs`; `npm run dev:tabletop`, then open `http://127.0.0.1:8766/tabletop/practice?save=local`.
- Sky Tablet: `node --test tests/geometry-lab.test.mjs`; `npm run check` and `npm run serve`.
- Marketing site: `npm ci && npm run build`; `npx playwright test tests/evidence-coverage.spec.ts` after browser installation.
- Flask: follow the local setup and `python -m pytest -q`; open `/database-lab` on the local app.

## Independent runtime smoke evidence

[Workflow source](../../.github/workflows/independent-runtime.yml) · [Execution commands](../../scripts/independent-runtime-smoke.sh) · [Workflow runs](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/workflows/independent-runtime.yml).

The nine product jobs pin exact public source revisions, install required dependencies before isolation, then enter a new Linux network namespace containing only the loopback interface. They verify that no external route exists and run the scoped exercises as an unprivileged runner with an empty environment except explicit runtime settings. No commercial AI credentials are passed. The matrix includes candidate revisions, not necessarily deployed or merged code. The website browser test uses a local server; most other entries are functional unit/CLI tests rather than browser acceptance. Namespace failure fails the job; no online fallback. Installation may need internet, and full application independence, reproducible dependency supply chains, OS sandboxing, production alignment and usability are not certified by this smoke test. [First isolation run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47397918618): eight of nine exercises passed; the marketing site failed at build time because `next/font/google` fetched four font families. Marketing PR #34 now removes remote font retrieval and defaults hosting analytics to off; the revised source is pinned for retest. The typography is now platform-native, so exact visual equivalence is not claimed. [Corrected run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47398511016) passed all nine scoped jobs; [repeat run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47403134222) also passed. [Source vault synthetic restore and corruption test](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47403134452) passed. The next matrix revises ORQEVIA, Portal and Living Worlds pins and includes their local-only / retired-provider contract tests; results are separate from earlier runs. Read actual completed job results before reporting a pass.

## Provider-retirement and portability checkpoint

- ORQEVIA [#517](https://github.com/AndrewLamSingapore/orqevia/pull/517) merged at `b0c85839f3dec59a6c760f79463412953e13c452`, with [post-merge CI passed](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47402885661). Local-only is an opt-in migration profile; owner-host activation and full egress qualification remain unverified.
- Portal [#158](https://github.com/AndrewLamSingapore/the-portal/pull/158) and Living Worlds [#99](https://github.com/AndrewLamSingapore/living-worlds/pull/99) passed revised source CI; hosting checks still fail and remain parked. Prepared local alternatives are not equivalent to unrestricted generative AI.
- ORQEVIA [#519](https://github.com/AndrewLamSingapore/orqevia/pull/519) carries the verified benchmark changes from #518 onto the newer merged baseline. Merged at `12c5273ca3f86fcf7063942a90777f2f565ccad2`; [post-merge CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47404283975) passed.
- Physical ABEX and DELL qualification is parked. No host performance or completed owner-data restoration claim. See the [local-first mandate](LOCAL-FIRST-ENGINEERING.md).

## Offline installation qualification

- [Flask offline Python installation](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47404235062) passed on Linux/Python 3.12 using checksummed binary wheels, a fresh virtual environment, no external route and the full application test suite. This is the candidate source, not submitted coursework deployment.
- [ORQEVIA locked offline Python installation](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47404561728) passed on Linux/Python 3.12 using its existing lock hashes, a fresh environment and selected SDK, local policy, benchmark and SQLite tests. No model weights or live inference were qualified.
- [Offline browser application installation workflow](../../.github/workflows/offline-browser-install.yml) adds six exact-source npm reinstalls from a separately populated local cache, deletes the disposable dependency tree before isolation and runs scoped tests or builds with networking disabled. Node major versions follow owning package engines. Results pending; no pass assumed.
- Initial package acquisition remains online. These are CI-based portability checks, not owner-controlled archival or cross-platform installation certification. Vercel remediation and physical ABEX/DELL qualification remain parked.

## Dependency retirement and recovery checkpoint

- Authority Engine [#196](https://github.com/AndrewLamSingapore/authority-engine/pull/196) retires native canvas and 35 exclusively reachable dependencies. Existing tracked social preview PNG and metadata are unchanged; the build validates PNG structure and dimensions using Node standard libraries. Quality passed on initial candidate; revised offline installation and browser acceptance remain separately gated.
- Five of six browser application clean offline installs passed in [47405042998](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47405042998); Authority Engine failed specifically at native canvas installation. The new matrix uses #196 instead of acquiring compilation prerequisites. No pass is transferred to the revised candidate.
- Maxwell [#16](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/pull/16) fixes the installed package's missing fictional demo policy; the earlier package build and 26 source tests passed but CLI execution outside the checkout failed. The revised package retains a byte-parity test and explicit policy override. Offline reinstall pending.
- ORQEVIA [#521](https://github.com/AndrewLamSingapore/orqevia/pull/521) passed all three integration workflows and merged at `3810c5fa4b22500d2709a0031f328cee5f72bdf2`. Post-merge and revised offline install evidence pending. No actual owner data restored.

## Nine-product offline installation checkpoint — verified

All nine executable repositories passed the applicable clean offline installation and scoped exercise on the exact pins recorded in [reviewed-revisions-20261205.json](reviewed-revisions-20261205.json). The profile repository pin is the evidence-producing checkpoint, not a tenth executable application.

- [Six browser applications](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47406333080): all passed, including Authority Engine with native canvas retired and the full build.
- [Flask and Maxwell](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47406332913): both passed; Maxwell's installed CLI ran outside the source checkout.
- [ORQEVIA locked Python installation](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47406332946): passed on merged SQLite recovery revision. [ORQEVIA post-merge CI](https://github.com/AndrewLamSingapore/orqevia/actions/runs/47406039334) passed.
- [Latest scoped runtime isolation](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47406333102) and [synthetic source recovery](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47406332917) passed.

The source-vault manifest can be used in a separately authorized owner-controlled acquisition and backup operation. It includes unmerged candidates and is not a production release manifest. Dependency caches were acquired online on disposable Linux runners; no actual owner-side archive, model weight installation, complete service recovery, hardware or deployment qualification is claimed. Historical failure notes above remain evidence, superseded only within the specified scope.

## Remaining release gates

[Acceptance register #195](https://github.com/AndrewLamSingapore/authority-engine/issues/195) tracks clean installation, blocked external AI egress, meaningful browser interaction, persistence, version alignment, maintenance and portability. This checkpoint is not a complete network-isolated audit. Vercel build-rate remediation is explicitly parked; do not promote unobserved production deployments, remove safety boundaries or change billing to satisfy this register. No scientific, commercial, competitive, animal-health or unaided-authorship claims are made.
