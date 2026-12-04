# Local-first engineering and intellectual property mandate

Owner direction, 5 December 2026. This is a working architecture and acceptance policy, not a declaration of legal ownership, patent novelty or completed product qualification.

## Scope and parked work

- No mandatory commercial AI inference or subscription in the accepted local execution profile.
- Each product owns its domain logic; Authority Engine is a discovery and evidence hub, not a required runtime service.
- Python is preferred for scientific computation, orchestration and domain engines; browser-native interfaces remain where appropriate. Optimize measured bottlenecks, not language counts.
- Vercel build-rate remediation and physical ABEX/DELL hardware qualification are explicitly parked. No hardware changes, live model replacement, paid upgrades or production service cutovers under this programme.
- Keep existing public mirrors and protected owner systems available until their alternatives are proven.

## Domain intelligence and provenance register

| Product | Candidate original engineering | Existing evidence or qualification boundary |
| --- | --- | --- |
| Authority Engine | Deterministic policy classification, evidence and trust mechanisms | Policy lab exhaustive fixture comparison; not legal certification |
| ORQEVIA | Governed execution, specialist orchestration, evidence receipts | Actual local SDK and local-only inference profile; model weights and runtime are third-party components |
| VELYQUA | Aquatic decision logic, uncertainty and prediction | Synthetic rule demonstration; no validated animal-health prediction implied |
| THE PORTAL | Hypothesis scaffolds, evidence evolution and knowledge discovery | Deterministic local artifact export and lexical retrieval; no claim of generative-model equivalence |
| Living Worlds | Game-state transitions, procedural narrative, replay | Local action journal and prepared cinematics; hosted campaign still needs database/auth |
| Sky Tablet | Reproducible mathematical experiments | Python/browser arithmetic parity; not evidence of ancient intent |
| Maxwell | Operational estimation and optimization | Python/browser parity on synthetic workload; no commercial rates certified |

Before asserting proprietary rights, record the exact commit, contributor/author role, date, problem, proposed mechanism, prior art, third-party components and licenses, AI-assisted development provenance, evaluation data rights, test results and disclosure history. Do not remove attribution, license notices or historical ledgers. Review any potentially patentable mechanism privately with a qualified IP professional before further public disclosure; the existing public history may affect eligibility.

## Owner licensing direction — 5 December 2026

The owner directs continued free access and use for engineering and evaluation, and does not consider the preliminary rights inventory an obstacle to this work. Preserve the existing MIT license in ORQEVIA and Authority Engine's existing rights-reserved notice. This direction does not silently relicense other repositories, establish an unrestricted third-party redistribution grant, or supersede upstream terms. No license file or copyright notice has been changed.

## Portable release acceptance

1. Export exact source revisions and dependency lockfiles into owner-controlled storage; retain checksums, license texts and source provenance.
2. Build offline installation media after an explicit dependency acquisition stage. Document what must be fetched and pin artifacts. Do not bundle credentials or private records.
3. Restore into a disposable isolated environment, exercise the product, export and import data using documented schemas, and verify lossless restoration and checksums.
4. Keep deployment, identity, data storage and local inference separately replaceable. Use SQLite or PostgreSQL where suitable; hosted services remain until an equivalent authorized replacement is tested.
5. Preserve authentication, tenant boundaries, audit history and fail-closed execution. Do not bypass release checks to claim independence.
6. Qualify quality, correctness and performance separately. Deterministic fixtures, Python parity and network isolation are evidence for their defined scope; they do not certify all model tasks, real-world outcomes or local hardware.

## Source vault utility

`scripts/source-vault.py` creates full-ancestry Git bundles from an explicit JSON mapping of the ten repository names to reviewed full commit IDs, then verifies checksums and restores each into a fresh bare repository. Run `python scripts/source-vault.py create /path/to/new-vault --revisions reviewed.json` after reviewing available storage and the selected revisions. Later, disconnected, run `python scripts/source-vault.py verify /path/to/vault`. Python 3.11+ and Git are required. Git LFS objects, submodule repositories, dependencies, external assets and database contents are not included. For persistent recovery, use `python scripts/source-vault.py restore /path/to/vault --revisions /path/to/independently-retained-revisions.json --output /path/to/new-restored-sources`. The destination must be new. A completion receipt is written only after all ten bare repositories restore and pass Git integrity checks at the expected revisions; an interrupted destination is incomplete and must not be treated as verified. The independently retained expected revisions help detect a replaced manifest; this is not a signature or proof of archive authenticity. This is source portability only. The manifest needs an independently trusted copy or signature to establish authenticity. The synthetic regression test is `python scripts/test-source-vault.py`. No actual owner-machine source archive is created by this commit.

## Python performance protocol

Use representative deterministic fixtures, correctness parity and repeatable measurements: median/p95 wall time, CPU time, memory and throughput. Separate model generation timing from Python overhead. Only promote improvements with no correctness regression; use vectorization, algorithm changes, native acceleration or concurrency when demonstrated useful. Hardware-specific limits, SSD thermal qualification and sustained load are parked. No host performance claim follows from CI or an isolated fixture.

## Release tracking

[Acceptance register](https://github.com/AndrewLamSingapore/authority-engine/issues/195) · [Existing scoped isolation result, nine of nine](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47398511016). New source revisions require new evidence; do not transfer old test results to later revisions.
