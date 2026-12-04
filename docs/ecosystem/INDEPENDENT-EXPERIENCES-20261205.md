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

The nine product jobs pin exact public source revisions, install required dependencies before isolation, then enter a new Linux network namespace containing only the loopback interface. They verify that no external route exists and run the scoped exercises as an unprivileged runner with an empty environment except explicit runtime settings. No commercial AI credentials are passed. The matrix includes candidate revisions, not necessarily deployed or merged code. The website browser test uses a local server; most other entries are functional unit/CLI tests rather than browser acceptance. Namespace failure fails the job; no online fallback. Installation may need internet, and full application independence, reproducible dependency supply chains, OS sandboxing, production alignment and usability are not certified by this smoke test. [First isolation run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47397918618): eight of nine exercises passed; the marketing site failed at build time because `next/font/google` fetched four font families. Marketing PR #34 now removes remote font retrieval and defaults hosting analytics to off; the revised source is pinned for retest. The typography is now platform-native, so exact visual equivalence is not claimed. Read actual completed job results before reporting a pass.

## Remaining release gates

[Acceptance register #195](https://github.com/AndrewLamSingapore/authority-engine/issues/195) tracks clean installation, blocked external AI egress, meaningful browser interaction, persistence, version alignment, maintenance and portability. This checkpoint is not a complete network-isolated audit. Vercel build-rate remediation is explicitly parked; do not promote unobserved production deployments, remove safety boundaries or change billing to satisfy this register. No scientific, commercial, competitive, animal-health or unaided-authorship claims are made.
