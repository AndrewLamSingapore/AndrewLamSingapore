# Break Every Mould — comparative qualification candidate

11 December 2026. This is a proposed evaluation mechanism under [existing outcome-validation issue #82](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/82), not a parallel status authority or a release decision. ORQEVIA's STATUS.md remains the portfolio status record; each repository owns its domain, fixtures and implementation. Only Lam promotes Verified status. ABEX execution is deferred. Preserve the cloud-independent core, security and rollback boundaries.

## Ten candidate experiments

| Owner | Differentiating experiment | Paired baseline and primary metric (proposed) | Mandatory guard |
| --- | --- | --- | --- |
| orqevia | Bounded hybrid constraint reasoning | Existing symbolic-only route; correct solved fixtures per fixed resource budget | No unauthorized actions, invalid witnesses or false UNSAT |
| authority-engine | Evidence-native visitor experience | Existing visitor route; correct independent comprehension of claims and limitations | No unsupported claims, accessibility regression or disclosure |
| living-worlds | Causal world continuity | Existing deterministic practice; consistent replay of scripted state transitions | No cross-campaign data exposure or rule divergence |
| the-portal | Falsifiable discovery | Existing deterministic discovery; independently scored testable hypotheses with provenance | No fabricated citations or unapproved spending |
| sky-tablet | Reproducible competing models | Existing model; held-out error against a preregistered null comparator | No historical intent or scientific discovery claim |
| velyqua | Missing-data-aware advisory intelligence | Existing care rules; calibrated synthetic scenario accuracy | No unsafe advice, diagnosis, dosing or physical control |
| velyqua-website | Product-science interaction | Existing visitor exercise; correct understanding of missing evidence | No false sensing claims or accessibility regression |
| maxwell-operations-toolkit | Explainable workload sensitivity | Existing estimator; held-out illustrative error and assumption traceability | No commercial quotation or savings claim |
| lam-flask-portfolio | Isolated recovery learning exercise | Disposable copy of submitted application; recovery success against fixture | Preserve submitted coursework and live records unchanged |
| AndrewLamSingapore | Evidence discovery and drift detection | Existing directory; correct source/evidence resolution in fixed visitor tasks | No duplicate status authority or false release claim |

These are experiment candidates, not observed capabilities or committed thresholds. Agree fixed cases, units, direction, minimum improvement, maximum case regression and independent review before measurement. Hold the baseline and candidate revisions immutable; use the same cases and conditions. For physical or human outcomes, obtain consent and relevant independent domain review; never publish raw private data.

## Runnable Python evaluator

The standard-library script `scripts/paired_breakthrough_evaluation.py` accepts two JSON files. The plan keys are repository, baseline_sha, candidate_sha, metric, direction (higher/lower), min_cases, min_median_gain, max_case_regression and case_ids. The observation keys are repository, baseline_sha, candidate_sha, metric and cases (each row: id, baseline, candidate, guard_violation). SHAs must be distinct full lowercase Git SHA-1 strings. IDs must match exactly; duplicate JSON keys, nonfinite numbers, booleans used as measurements, and unplanned/missing cases are rejected. A reported guard violation or excess case regression blocks a favorable result even if median improvement is high.

Run:
```sh
python -m unittest discover -s scripts -p test_paired_breakthrough_evaluation.py -v
python scripts/paired_breakthrough_evaluation.py plan.json observations.json
```

Exit 0 means the supplied candidate meets the supplied numeric criteria, 1 means criteria not met, 2 invalid input. The tool cannot establish the truth of supplied observations, preregistration timestamp, revision existence, statistical significance, independent review, or production acceptance. A separate signed or otherwise independently retained evidence record and review are required. No production execution or deployment is performed; no new cloud dependency is introduced. This is a reusable local evaluation primitive, not a replacement for owning tests or existing portfolio contracts.

Follow [Python-first migration #153](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/153), [public UX qualification #100](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/100), and [release acceptance #84](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/84) rather than duplicating those workstreams.
