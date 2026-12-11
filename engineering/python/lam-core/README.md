# lam-core (0.1.0 candidate)

A zero-runtime-dependency Python library for shared validation. No service, provider, database, credentials or privileged operations. This is source-only engineering infrastructure, not a runtime for the profile repository.

## Local validation
From this directory, in a disposable Python 3.10+ environment:
```sh
python -m pip install .
python -m unittest discover -s tests -v
```

Public API: `require_nonblank(value, field="value")` and `require_positive_finite(value, field="value")`. They preserve valid input and raise ValueError on invalid input. Boolean and non-int/float numeric types are intentionally rejected; integration adapters must preserve the consumer's existing accepted types and error behavior or document a deliberate change.

Do not substitute these validators into authorization, signatures, safety-critical thresholds or existing contracts without compatibility review. No PyPI publication or external license grant is implied. Until release and consumer tests pass, use only for evaluation.
