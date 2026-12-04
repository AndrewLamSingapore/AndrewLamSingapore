# Operational evidence refresh — 4 December 2026

Snapshot of source references and dated qualification evidence; not a live runtime status record. Canonical status remains [ORQEVIA STATUS.md](https://github.com/AndrewLamSingapore/orqevia/blob/main/STATUS.md). See [previous dated baseline](VERIFIED-MATURITY-REFRESH-20261204.md). Vercel and production signing remain parked.

## Source inventory before this refresh

| Repository | Observed latest commit | Qualification and remaining work |
| --- | --- | --- |
| AndrewLamSingapore | fbc750fa19abfb6818753872a676b838b99b2269 | Portfolio archive, contract digest verification and scoped CI merged; [post-merge CI](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47319374718) and [status checks](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47319374753) passed. |
| authority-engine | fce8cba979aab423199ac53aba2bddf78de35405 | Shared historical synthetic verifier; loading performance and professional publication refresh pending. |
| orqevia | 37c79a74affbc6d4e3e96546fe129e880bbecfd5 | Merged bounded wire verifier; 52/52 cross-language tests, synthetic valid-receipt p95 369.536 µs; no new inference or runtime claim. |
| velyqua | b676a77e46fb28f6af559175d2edd741ef6d9a08 | Archived dependency and thermal candidates qualified; 7 to 0 known npm findings in dependency candidate, 11 thermal tests and 29 application test files passed. Source and deployment unchanged. |
| velyqua-website | 7eb8e7c857f4d5440526fe46ebd78ff1fc902c5b | Next 16.5.0 candidate: 2 to 0 known npm findings, type generation, production build, 16 browser tests and static export passed. WebGL retirement PR #33 held. |
| the-portal | 192be83268dc72d6f686e3570e3d400fc2df0ec8 | Retrieval allocation candidate archived, exact 3,200/3,200 comparisons passed. Source and deployment unchanged. |
| living-worlds | aaf25c87c81ae0b135aa0afdf089f037e53bef7b | Isolated database recovery passed previously; gameplay performance review remains. |
| sky-tablet | 0282dd1166621aef59b505a3a533113fdebd0758 | Public seed recovery and existing research tests passed previously; numerical reuse experiment passed 2,121 bit-identical comparisons and 59 research tests, but marginal timing improvement did not justify adoption. Original model retained. |
| maxwell-operations-toolkit | 50a07f7d538092b3af882f88ac42c870de801756 | Archived bounded-policy candidate: 25 tests and 288 unchanged oracle comparisons on each of Python 3.10 and 3.12. Source unchanged. |
| lam-flask-portfolio | 7b6c4abb82cb4a287ca6caea04215125106c631b | Candidate resolutions: 11 container and 15 dev packages, no known advisory matches. Installed deployment inventory unverified; retain coursework. |

## New measured outcomes (synthetic CI workloads only)

| Measure | Baseline | Candidate | Evidence |
| --- | --- | --- | --- |
| Maxwell Python 3.10 calculation median batch mean | 4.524 µs | 5.468 µs | [PR 72 qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47318412320) |
| Maxwell Python 3.12 calculation median batch mean | 4.174 µs | 5.278 µs | Same run; safety/context isolation trade-off, not a speed improvement. |
| Portal hybrid retrieval | 5.382 ms | 4.408 ms | [PR 74 qualification](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47319066416) |
| Portal lexical retrieval | 4.956 ms | 3.998 ms | Same run. |
| Portal binary-frequency BM25 baseline | 5.651 ms | 4.785 ms | Same run; existing scoring semantics preserved. |

Portal: 2,000 synthetic records, 40 queries, seven alternating batches, 280 timed calls per method per implementation; excludes network, external embedding, database and user-facing latency. Maxwell: 20,160 calls per implementation per Python version, excludes I/O and startup. No field accuracy or commercial savings claim.

Genesis [qualification run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47319729054): pole 8.083 → 8.067 µs (0.2%); full evaluation 14.309 → 14.115 µs (1.4%). 44,541 calls per method per implementation. All 2,121 epoch outputs bit-identical; 59 research tests passed. Single-run marginal improvement does not justify additional release maintenance. Candidate and one-off workflow removed from the proposed active archive; original experiment remains in [tested revision](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/9880385115d277d11ce4df8acbf9e6e858e9da09). No independent scientific validation.

## Held-release custody and acceptance

[Qualified archive](https://github.com/AndrewLamSingapore/AndrewLamSingapore/tree/761a67ed37d31a765a7de1c0870d1c0f4ae00dc9/release-candidates/) retains manifest/lockfile and website patch bytes; [PR 69](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/69) archived and rechecked them; [PR 70](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/70) thermal safeguards; [PR 71](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/71) actual contract content digest verification; [PR 72](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/72) Maxwell; [PR 73](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/73) scoped CI; [PR 74](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/74) Portal.

Before release: verify exact owning source and drift, apply candidates in the owning repository and repeat product gates; independently verify preview, rollback and live end-to-end acceptance. No production key changes. Historical reports, signed vectors, active compatibility shims and recovery mechanisms remain protected. The original npm findings are not claimed resolved in current production.

## Public positioning draft update (not published to external channels)

Human-directed, evidence-driven engineering across operational decision support, aquarium observation, accountable intelligence, discovery and interactive research. Demonstrated source-level reproducibility, bounded synthetic verification, isolated recovery and measurable computational improvements; external scientific validation, physical sensing, commercial impact and live operational acceptance remain separate. No LinkedIn, executive deck, cinematic or deployed Authority Engine edit is asserted by this record.


Historical custody note: the Authority Engine, Maxwell, THE PORTAL and Living Worlds candidate copies were verified byte-identical to their merged owning source and retired from the active profile tree. The links above are pinned to the historical archive. VELYQUA release custody remains active; this is not a runtime release claim.
