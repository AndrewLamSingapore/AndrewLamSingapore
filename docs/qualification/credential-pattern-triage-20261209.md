# Credential-pattern triage — 2026-12-09

Scope: the eight location-only credential indicators from source screening run [48212018089](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/48212018089). Reviewed exact pinned source context, not credential validity. No literal values copied, tested, or transmitted to any credential-verification endpoint.

| Repository | Revision | Location | Classification | Rationale |
|---|---|---|---|---|
| authority-engine | 67e0930e2ec99dea3f4b72a07939aa6c58b9d00d | src/lib/insights.js:89 | False positive | Public project slug used as an object key; pattern matches a substring of an ordinary word. |
| orqevia | 88ac6388a82a93efa8c4129098c3c1175bd27664 | governance/observations/abex-post-restart-20261012.json:119 | False positive | Task identifier embedded in historical receipt path; no credential value in matched context. Historical path disclosure is a separate privacy review. |
| orqevia | same | tests/test_canonical_secret_scan.py:44 | Test fixture | Explicit task-path negative-control test. |
| orqevia | same | tests/test_fabric_foundations.py:73–74 | Two test fixtures | Complete/truncated private-key-marker redaction cases with fixture body, not key material. |
| orqevia | same | tests/test_scaffolding.py:121,124 | Two test fixtures | Credential-shaped negative/adversarial scanner test literals. |
| orqevia | same | tests/test_sovereign_isolation_20261021.py:54 | Test fixture | Task-shaped token in isolated test environment; not verified as live or reused outside test. |

Disposition: two false positives and six test-context matches; no confirmed exposed credential in these eight reviewed observations. This does not establish absence of secrets in the full source history, private settings, artifacts, or unscanned files. No global suppression of credential rules, credential rotation, history rewrite, or production changes. Revalidate when pinned source changes. Other source security indicators remain open.
