"""Native source qualification of six additional domain functions.

Only pinned public code and fictional fixtures. No application startup, user
database, private host, production action, network inference or model service.
"""
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import types
from pathlib import Path

REVISIONS = {
    "orqevia": "35adb41ea4d55b12e204bd413599e583acb4b17d",
    "authority-engine": "bd7ad5d6797b483d29853591d5f3f0f1cfadbb0a",
    "velyqua": "aa337b644878d489cca5a1fea99a403a1c8088b3",
    "sky-tablet": "0869821016b0935a245f6a388eedac90275b5d0d",
    "velyqua-website": "8a335409c5560ebbcc727856a131c943b00523ba",
    "AndrewLamSingapore": "5337725e0f45bfcc21980d19573d533606f2024e"
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("missing pinned module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def check(condition):
    if not condition:
        raise AssertionError("native fixture gate failed")


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("invalid fixture accepted")


def main(root):
    for name, sha in REVISIONS.items():
        actual = subprocess.check_output(
            ["git", "-C", str(root / name), "rev-parse", "HEAD"], text=True, timeout=10
        ).strip()
        check(actual == sha)
    reports = []
    def report(name, count, capability):
        reports.append({"repository": name, "revision": REVISIONS[name],
                        "cases_passed": count, "capability": capability})

    os.environ.pop("ORQEVIA_OPEN_ACCESS", None)
    os.environ.pop("SKY_TABLET_LAM_CORE_ENABLED", None)
    # Load exact module files as a package without starting ORQEVIA's application.
    folder = root / "orqevia/app"
    package = types.ModuleType("atomic_native_app")
    package.__path__ = [str(folder)]
    sys.modules[package.__name__] = package
    m = load("atomic_native_app.deterministic_ops", folder / "deterministic_ops.py")
    ops = m.DeterministicOps(source_version=REVISIONS["orqevia"])
    check(ops.execute("sha256", b"abc") == hashlib.sha256(b"abc").hexdigest())
    check(ops.execute("sha256", b"abc") == hashlib.sha256(b"abc").hexdigest() and ops.metrics["hits"] == 1)
    rejected(lambda: ops.execute("json_validate", b'{"x":1,"x":2}'))
    rejected(lambda: ops.execute("unsupported", b"abc"))
    check(ops.metrics["model_calls"] == 0)
    report("orqevia", 5, "exact hash, cache, strict JSON and unsupported operation")

    a = load("native_boundary", root / "authority-engine/scripts/evidence_boundary_lab.py")
    for values in __import__("itertools").product(a.STATES, repeat=len(a.STAGES)):
        gaps = [stage for stage, value in zip(a.STAGES, values) if value != "matching_pass"]
        row = a.diagnose(dict(zip(a.STAGES, values)))
        check(row["synthetic_only"] and row["unresolved_stages"] == gaps
              and row["next_gap"] == (gaps[0] if gaps else None))
    rejected(lambda: a.diagnose({}))
    report("authority-engine", 257, "fictional evidence stage consistency")

    v = load("native_aquatic", root / "velyqua/aquatic_core/laboratory.py")
    check(v.arithmetic_preview(40, 0, 25)["estimatedNitrate"] == 30)
    check(v.arithmetic_preview(40, 5, 100)["estimatedNitrate"] == 5)
    rejected(lambda: v.arithmetic_preview(True, 0, 25))
    rejected(lambda: v.arithmetic_preview(40, 0, 101))
    report("velyqua", 4, "fictional arithmetic and input boundaries; not animal care")

    s = load("native_genesis", root / "sky-tablet/labs/evidence/registry.py")
    result = s.experiment(100, 200, 1000)
    check(result["scaled_height_km"] == 100 and result["scaled_perimeter_km"] == 800)
    check(math.isclose(result["reference_equatorial_km"], 2 * math.pi * 6378.137))
    rejected(lambda: s.experiment(0, 200, 1000))
    rejected(lambda: s.experiment(float("nan"), 200, 1000))
    report("sky-tablet", 4, "numerical experiment only; no scientific inference")

    w = load("native_website", root / "velyqua-website/website_core/measurement_agreement.py")
    for offset in (0, 2, 4):
        for width in (1, 2, 3):
            check(w.interval_example(offset, width)["overlap"] == (offset <= width + 1))
    rejected(lambda: w.interval_example(True, 1))
    rejected(lambda: w.interval_example(0, 4))
    report("velyqua-website", 11, "fictional interval teaching projection only")

    p = load("native_contracts", root / "AndrewLamSingapore/portfolio-contracts/generated/python/portfolio_contracts.py")
    valid = dict(tenant_id="fictional", actor_id="fixture", actor_type="user",
                 action="fixture.read", parameters={}, context={}, correlation_id="fixture-c",
                 idempotency_key="fixture-i", schema_version="1.0.0", timestamp="2026-01-01T00:00:00Z")
    check(p.validate_action_envelope(valid)["valid"])
    check(not p.validate_action_envelope(dict(valid, schema_version="2.0.0"))["valid"])
    check(not p.validate_action_envelope(dict(valid, actor_type="unregistered"))["valid"])
    check(not p.validate_action_envelope(dict(valid, unexpected=True))["valid"])
    report("AndrewLamSingapore", 4, "generated action contract validation; not authorization")


    # Compose three existing native implementations on fictional evidence only.
    # A checksum is integrity, not authentication; schema validity is not authority.
    def compose_receipt(raw, expected_digest, expected_correlation):
        try:
            ops.execute("json_validate", raw)
            if ops.execute("sha256", raw) != expected_digest:
                return "integrity_mismatch"
            envelope = json.loads(raw)
            if not p.validate_verification(envelope)["valid"]:
                return "invalid_contract"
            # The shared verification schema permits an empty reference list.
            # A complete fictional receipt needs at least one evidence reference.
            if not envelope["evidence_refs"]:
                return "insufficient_evidence"
            if envelope["correlation_id"] != expected_correlation:
                return "correlation_mismatch"
            # These mappings are stipulated teaching fixtures, not proof of CI,
            # deployment, authenticity or independently observed outcomes.
            states = {
                "source": "matching_pass",
                "ci": "matching_pass" if envelope["command_status"] == "accepted" else "missing",
                "deployment": "matching_pass" if envelope["execution_status"] == "verified" else "missing",
                "outcome": "matching_pass" if envelope["outcome_status"] == "observed" else "missing",
            }
            diagnostic = a.diagnose(states)
            check(diagnostic["synthetic_only"] is True)
            return "fictional_complete" if not diagnostic["unresolved_stages"] else "fictional_incomplete"
        except (ValueError, TypeError, KeyError, RecursionError):
            return "invalid_input"

    envelope = dict(correlation_id="fixture-verification", command_status="accepted",
                    execution_status="verified", outcome_status="observed",
                    evidence_refs=["synthetic:fixture"], verified_at="2026-01-01T00:00:00Z",
                    schema_version="1.0.0")
    def encoded(value):
        return json.dumps(value, sort_keys=True, allow_nan=False).encode()

    raw = encoded(envelope)
    sha = hashlib.sha256(raw).hexdigest()
    correlation = envelope["correlation_id"]
    cases = [
        (raw, sha, correlation, "fictional_complete"),
        (raw, "0" * 64, correlation, "integrity_mismatch"),
        (raw, sha, "other", "correlation_mismatch"),
    ]
    for change, expected in (
        ({"schema_version": "2.0.0"}, "invalid_contract"),
        ({"evidence_refs": []}, "insufficient_evidence"),
        ({"command_status": "rejected"}, "fictional_incomplete"),
        ({"execution_status": "failed"}, "fictional_incomplete"),
        ({"outcome_status": "pending"}, "fictional_incomplete"),
    ):
        candidate = encoded(dict(envelope, **change))
        cases.append((candidate, hashlib.sha256(candidate).hexdigest(), correlation, expected))
    for candidate in (b'{"x":1,"x":2}', b'{"x":NaN}'):
        cases.append((candidate, hashlib.sha256(candidate).hexdigest(), correlation, "invalid_input"))
    for index, (candidate, expected_sha, expected_id, expected) in enumerate(cases):
        observed = compose_receipt(candidate, expected_sha, expected_id)
        if observed != expected:
            raise AssertionError(f"native composition case {index}: expected {expected}, got {observed}")
    check(ops.metrics["model_calls"] == 0)
    composition = {"scope": "fictional in-process native composition; no authenticated receipt or release",
                   "repositories": ["orqevia", "AndrewLamSingapore", "authority-engine"],
                   "cases_passed": len(cases), "model_calls": 0,
                   "production_qualified": False, "execution_authority": False}

    print(json.dumps({"scope": "pinned native fictional qualification only",
                      "production_qualified": False, "execution_authority": False,
                      "model_calls": 0, "domains": reports, "native_composition": composition}, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
