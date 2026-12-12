"""Exercise actual domain-owned pure functions, not the reference contract.
Pinned fictional inputs only. No private records or domain execution authority.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("missing module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def require(condition):
    if not condition:
        raise AssertionError("native qualification failed")


def main(root):
    expected = {
        "maxwell-operations-toolkit": "95ee56031c6f08e59a8aaaf262189d5af18987a7",
        "lam-flask-portfolio": "5d84cda1da6f83361da23bf247d66e4644d426b8",
    }
    for name, sha in expected.items():
        require(subprocess.check_output(["git", "-C", str(root / name), "rev-parse", "HEAD"],
                                        text=True, timeout=10).strip() == sha)
    m = load("native_estimator", root / "maxwell-operations-toolkit/maxwell_toolkit/estimator.py")
    policy = m.EstimatorPolicy.from_mapping(dict(cartons_per_worker_hour=10, base_worker_hours=0,
        per_additional_sku_factor=0, special_handling_multiplier=1, hourly_rate_sgd=1,
        mobilisation_fee_sgd=0, billing_increment_hours=1, markup_percent=0))
    request = m.QuoteRequest("stuff", "20ft", 80, 1, 2)
    rows = []
    for hours, expected_crew in ((4, 2), (8, 1), (0.5, None)):
        result = m.compare_crews(request, policy, 4, hours)
        require(result["recommendedCrew"] == expected_crew)
        rows.append({"target_hours": hours, "crew": result["recommendedCrew"]})
    try:
        m.compare_crews(request, policy, 65, 4)
    except m.QuoteValidationError:
        pass
    else:
        raise AssertionError("unsafe crew bound")
    f = load("native_sqlite", root / "lam-flask-portfolio/sqlite_lab.py")
    for scenario, final in (("commit", 2), ("rollback", 1), ("constraint", 1)):
        result = f.run_lab(scenario)
        require(result["initial"] == 1 and result["final"] == final)
    try:
        f.run_lab("unsupported")
    except ValueError:
        pass
    else:
        raise AssertionError("unsupported SQLite operation accepted")
    print(json.dumps({"scope": "native fictional qualification, not live integration",
        "production_qualified": False, "model_calls": 0,
        "domains": [{"repository": "maxwell-operations-toolkit", "revision": expected["maxwell-operations-toolkit"],
                     "cases_passed": 4, "crew_fixtures": rows},
                    {"repository": "lam-flask-portfolio", "revision": expected["lam-flask-portfolio"],
                     "cases_passed": 4}]}))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
