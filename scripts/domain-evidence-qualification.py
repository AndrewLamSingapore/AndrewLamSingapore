"""Independently qualify existing public/fictional domain engines.

Run from a disposable CI checkout. No network, real records, commercial policy,
credentials, canonical event admission or runtime orchestration.
"""
import hashlib
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "domain_sources"


def run(repo, *args):
    result = subprocess.run(
        [sys.executable, "-B", *args],
        cwd=ROOT / repo,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return json.loads(result.stdout)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def genesis():
    request = {"version": 1, "resource": "graph", "params": {}}
    receipt = run("sky-tablet", "labs/operations/operations.py", "handoff", json.dumps(request))
    assert receipt == run("sky-tablet", "labs/operations/operations.py", "handoff", json.dumps(request))
    assert receipt["owner"] == "sky-tablet" and receipt["resource"] == "graph"
    graph = receipt["result"]
    ids = {node["id"] for node in graph["nodes"]}
    assert len(ids) == len(graph["nodes"]) and ids
    assert graph["edges"] and all(edge["from"] in ids and edge["to"] in ids for edge in graph["edges"])
    assert {"source", "claim", "hypothesis"} <= {node["kind"] for node in graph["nodes"]}
    assert receipt["seed_sha256"] == hashlib.sha256(
        (ROOT / "sky-tablet/labs/evidence/seed.json").read_bytes()
    ).hexdigest()
    return {"nodes": len(ids), "edges": len(graph["edges"]), "receipt_sha256": digest(receipt)}


def maxwell():
    args = ("-m", "maxwell_toolkit", "--operation", "stuff", "--size", "20ft",
            "--cartons", "70", "--skus", "1", "--crew", "1",
            "--policy", "config/demo_policy.json", "--json")
    result = run("maxwell-operations-toolkit", *args)
    assert result == run("maxwell-operations-toolkit", *args)
    assert result["status"] == "illustrative_non_binding_estimate"
    # Independent arithmetic: 0.75 + 70/70 = 1.75 hours; billed 2;
    # demo labour 36, mobilisation 120, markup 31.20, total 187.20.
    for key, expected in {"estimated_worker_hours": "1.75", "billable_worker_hours": "2",
                          "labour_cost_sgd": "36", "estimated_total_sgd": "187.20"}.items():
        assert Decimal(result[key]) == Decimal(expected), key
    return {"independent_numeric_checks": 4, "receipt_sha256": digest(result)}


def flask():
    result = run("lam-flask-portfolio", "-c",
                 "import json; from sqlite_lab import run_lab; "
                 "print(json.dumps({s:run_lab(s) for s in ('commit','rollback','constraint')}))")
    for scenario, final in {"commit": 2, "rollback": 1, "constraint": 1}.items():
        assert result[scenario]["initial"] == 1 and result[scenario]["final"] == final
        assert len(result[scenario]["rows"]) == final
        assert result[scenario]["rows"][0] == [1, "Original fictional record"]
    return {"fictional_transaction_checks": 3, "receipt_sha256": digest(result)}


if __name__ == "__main__":
    print(json.dumps({"genesis": genesis(), "maxwell": maxwell(), "flask": flask(),
                      "scope": "offline_public_or_fictional_evidence_only"}, sort_keys=True))
