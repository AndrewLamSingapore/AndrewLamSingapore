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



GATES = (
    "domain-owned implementation and authorization",
    "independent held-out and negative fixtures",
    "strongest equivalent deterministic comparator",
    "end-to-end quality, latency, peak RSS and resource measurements",
    "source and artifact digests plus independently authenticated receipts",
    "domain isolation, replay, rollback and runtime acceptance",
)
ATOM_IDS = dict(zip(NAMES, (
    "memory_revision_match", "evidence_revision_match", "synthetic_sensor_limit",
    "evidence_id_match", "simulation_capacity", "synthetic_interval_order",
    "public_projection_revision", "synthetic_workload_capacity",
    "fictional_record_id", "contract_version_match",
)))
LTE_DOMAINS = {"velyqua", "living-worlds", "sky-tablet", "maxwell-operations-toolkit"}


def exact_fields(value, fields):
    require(type(value) is dict and set(value) == set(fields.split()), "unexpected or missing fields")


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("nonfinite JSON constant")


def bounded_text(value, limit):
    require(type(value) is str and 0 < len(value) <= limit and value == value.strip()
            and all(ord(c) >= 32 and ord(c) != 127 for c in value), "invalid text")


def parse_manifest(raw):
    require(type(raw) is bytes and len(raw) <= 16384, "manifest exceeds limit or wrong type")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=strict_pairs,
                          parse_constant=reject_constant)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("invalid manifest encoding or depth") from exc
    stack = [(data, 0)]
    while stack:
        value, depth = stack.pop()
        require(depth <= 8, "manifest nesting exceeds limit")
        if type(value) is dict:
            stack.extend((v, depth + 1) for v in value.values())
        elif type(value) is list:
            stack.extend((v, depth + 1) for v in value)
    return data


def manifest_mutation_checks(name, raw):
    data = parse_manifest(raw)
    mutations = (
        ("unknown root", lambda d: d.update(unexpected=True)),
        ("missing field", lambda d: d.pop("existing_peer")),
        ("wrong peer", lambda d: d.update(existing_peer="../unknown.py")),
        ("wrong owner", lambda d: d.update(repository="other/repo")),
        ("authority", lambda d: d.update(execution_authority=True)),
        ("promotion", lambda d: d.update(production_qualified=True)),
        ("missing gate", lambda d: d["promotion_gates"].pop()),
        ("unknown atom", lambda d: d["atom"].update(id="unknown")),
        ("wrong operation", lambda d: d["atom"].update(operation="equal" if name in LTE_DOMAINS else "lte")),
        ("blank purpose", lambda d: d["atom"].update(purpose=" ")),
        ("blank boundary", lambda d: d["atom"].update(boundary="")),
        ("neural activation", lambda d: d["atom"].update(neural_candidate="unknown")),
        ("source binding", lambda d: d["observability"].update(source_binding="none")),
        ("automatic execution", lambda d: d["observability"].update(automatic_execution=True)),
        ("unknown fixture field", lambda d: d["atom"]["fixtures"][0].update(extra=True)),
        ("invalid fixture", lambda d: d["atom"]["fixtures"][0].update(expected=1)),
    )
    def reject(candidate, label):
        try:
            validate(name, candidate)
        except ValueError:
            return
        raise ValueError("mutation accepted: " + label)
    for label, mutate in mutations:
        candidate = json.loads(json.dumps(data))
        mutate(candidate)
        reject(json.dumps(candidate).encode(), label)
    for candidate, label in (
        (b'{"schema":1,"schema":2}', "duplicate key"),
        (b'{"x":NaN}', "nonfinite"),
        (b'[' * 1000 + b']' * 1000, "nesting"),
        (b' ' * 16385, "size"),
        (b'\xff', "encoding"),
        (b'[]', "root type"),
    ):
        reject(candidate, label)
    return len(mutations) + 6


def validate(name, raw):
    require(name in NAMES, "unknown repository")
    data = parse_manifest(raw)
    exact_fields(data, "schema repository qualification_status production_qualified execution_authority existing_peer atom promotion_gates observability")
    require(data["existing_peer"] == "research/neural_fabric_peer.py", "peer")
    require(data["promotion_gates"] == list(GATES), "promotion gates")
    require(data["schema"] == "atomic-mesh-domain-candidate.v1", "schema")
    require(data["repository"] == "AndrewLamSingapore/" + name, "owner")
    require(data["qualification_status"] == "candidate_only", "status")
    require(data["production_qualified"] is False, "production")
    require(data["execution_authority"] is False, "authority")
    atom = data["atom"]
    exact_fields(atom, "id operation purpose boundary implementation_status selection neural_candidate unsupported_input fixtures")
    require(atom["id"] == ATOM_IDS[name], "atom identity")
    bounded_text(atom["purpose"], 256)
    bounded_text(atom["boundary"], 256)
    require(atom["operation"] == ("lte" if name in LTE_DOMAINS else "equal"), "domain operation")
    exact_fields(data["observability"], "runtime_metrics source_binding private_data_transfer automatic_execution provider_activation")
    require(data["observability"]["source_binding"] == "require pinned revision at qualification", "source binding")
    require(atom["selection"] == "deterministic_first", "selection")
    require(atom["implementation_status"] == "reference_fixture_only", "implementation")
    require(atom["neural_candidate"] is None, "neural activation")
    require(atom["unsupported_input"] == "abstain", "abstention")
    require(atom["operation"] in ("equal", "lte"), "operation")
    require(all(data["observability"][k] is False for k in (
        "private_data_transfer", "automatic_execution", "provider_activation"
    )), "boundary")
    require(data["observability"]["runtime_metrics"] == "not_measured", "metrics")
    require(type(atom["fixtures"]) is list and len(atom["fixtures"]) == 3, "fixture count")
    for row in atom["fixtures"]:
        exact_fields(row, "inputs expected")
        require(type(row["inputs"]) is list and len(row["inputs"]) == 2, "fixture input shape")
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
            raw = handle.read(16385)
        report = validate(name, raw)
        report["manifest_mutation_checks_passed"] = manifest_mutation_checks(name, raw)
        reports.append(report)
    require(len({r["atom"] for r in reports}) == len(NAMES), "duplicate atom")
    print(json.dumps({"scope": "offline reference fixtures only", "reports": reports,
                      "production_qualified": False, "provenance_verified": False}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("provide local checkout root")
    main(Path(sys.argv[1]))
