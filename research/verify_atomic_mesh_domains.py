"""Offline atomic mesh candidate verifier; no network, model, or production access.

Usage: python -I -B research/verify_atomic_mesh_domains.py CHECKOUT_ROOT
CHECKOUT_ROOT contains ten separately checked-out repository directories.
This validates reference fixtures, not domain implementation or provenance.
"""
import hashlib
import json
import sys
from pathlib import Path

NAMES = (
    "orqevia", "authority-engine", "velyqua", "the-portal", "living-worlds",
    "sky-tablet", "velyqua-website", "maxwell-operations-toolkit",
    "lam-flask-portfolio", "AndrewLamSingapore",
)


def reference(operation, inputs):
    if type(inputs) is not list or len(inputs) != 2:
        return None
    a, b = inputs
    if operation == "equal" and type(a) is str and type(b) is str:
        if 0 < len(a) <= 128 and 0 < len(b) <= 128:
            return a == b
    if operation == "lte" and type(a) is int and type(b) is int:
        if abs(a) <= 10**9 and abs(b) <= 10**9:
            return a <= b
    return None


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate(name, raw):
    require(len(raw) <= 16384, "manifest exceeds limit")
    data = json.loads(raw)
    require(data["schema"] == "atomic-mesh-domain-candidate.v1", "schema")
    require(data["repository"] == "AndrewLamSingapore/" + name, "owner")
    require(data["qualification_status"] == "candidate_only", "status")
    require(data["production_qualified"] is False, "production")
    require(data["execution_authority"] is False, "authority")
    atom = data["atom"]
    require(atom["selection"] == "deterministic_first", "selection")
    require(atom["implementation_status"] == "reference_fixture_only", "implementation")
    require(atom["neural_candidate"] is None, "neural activation")
    require(atom["unsupported_input"] == "abstain", "abstention")
    require(atom["operation"] in ("equal", "lte"), "operation")
    require(all(data["observability"][k] is False for k in (
        "private_data_transfer", "automatic_execution", "provider_activation"
    )), "boundary")
    require(data["observability"]["runtime_metrics"] == "not_measured", "metrics")
    require(len(atom["fixtures"]) == 3, "fixture count")
    require({type(row["expected"]) for row in atom["fixtures"]} == {bool, type(None)}, "fixture types")
    require({row["expected"] for row in atom["fixtures"]} == {True, False, None}, "fixture coverage")
    for row in atom["fixtures"]:
        require(reference(atom["operation"], row["inputs"]) is row["expected"], "fixture mismatch")
    for invalid in (None, [], [True, False], [1.0, 2.0], [None, None], ["", ""], [10**10, 10**10]):
        require(reference(atom["operation"], invalid) is None, "invalid input accepted")
    return {"repository": name, "atom": atom["id"], "manifest_sha256": hashlib.sha256(raw).hexdigest(),
            "reference_fixtures_passed": 3, "negative_checks_passed": 7,
            "production_qualified": False, "execution_authority": False}


def main(root):
    reports = []
    for name in NAMES:
        path = root / name / "research" / "atomic_mesh_domain_v1.json"
        with path.open("rb") as handle:
            reports.append(validate(name, handle.read(16385)))
    require(len({r["atom"] for r in reports}) == len(NAMES), "duplicate atom")
    print(json.dumps({"scope": "offline reference fixtures only", "reports": reports,
                      "production_qualified": False, "provenance_verified": False}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("provide local checkout root")
    main(Path(sys.argv[1]))
