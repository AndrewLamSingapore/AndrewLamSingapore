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
    review = run("sky-tablet", "-c", """
import json
from labs.evidence.intelligence import assess, fingerprint, ROLES
candidate = dict(programme="P01", claim="Synthetic candidate only",
                 source_url="https://example.invalid/fixture", locator="fixture",
                 retrieved_on="2026-12-12", evidence_type="synthetic_experiment",
                 limitations="No observational evidence", alternative="Null hypothesis")
reviews = [dict(role=role, actor="fixture-" + role, fingerprint=fingerprint(candidate),
                verdict="pass", note="Structural fixture", source_url=candidate["source_url"],
                locator="fixture") for role in ROLES]
complete = assess(candidate, reviews)
blocked = assess(candidate, [dict(reviews[0], verdict="block"), *reviews[1:]])
incomplete = assess(candidate, reviews[:1])
try:
    assess(candidate, [reviews[0], dict(reviews[1], actor=reviews[0]["actor"])])
except ValueError:
    duplicate_rejected = True
else:
    duplicate_rejected = False
print(json.dumps(dict(complete=complete, blocked=blocked, incomplete=incomplete,
                      duplicate_rejected=duplicate_rejected)))
""")
    assert review["duplicate_rejected"] is True
    assert review["complete"]["state"] == "eligible_for_editorial_review"
    assert review["blocked"]["state"] == "blocked"
    assert review["incomplete"]["state"] == "incomplete"
    for key in ("complete", "blocked", "incomplete"):
        assert review[key]["publication_authorized"] is False
        assert review[key]["scientifically_validated"] is False
    return {"nodes": len(ids), "edges": len(graph["edges"]), "receipt_sha256": digest(receipt),
            "review_boundary_checks": 10, "review_fixture_sha256": digest(review)}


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
    fixture_args = ("-c", """
import json
from maxwell_toolkit.estimator import load_policy
from maxwell_toolkit.synthetic_commercial import run_synthetic_benchmark
from pathlib import Path
print(json.dumps(run_synthetic_benchmark(load_policy(Path("config/demo_policy.json")), 20261212, 12),
                 allow_nan=False, sort_keys=True))
""")
    benchmark = run("maxwell-operations-toolkit", *fixture_args)
    assert benchmark == run("maxwell-operations-toolkit", *fixture_args)
    assert benchmark["mode"] == "synthetic_fixture"
    assert benchmark["jobs"] == len(benchmark["rows"]) == 12
    assert len({row["id"] for row in benchmark["rows"]}) == 12
    for name, summary in benchmark["overall"].items():
        outcomes = [row["outcomes"][name] for row in benchmark["rows"]]
        assigned = [outcome for outcome in outcomes if outcome is not None]
        assert summary["jobs"] == 12
        assert summary["assigned"] == len(assigned)
        assert summary["unassigned"] == 12 - len(assigned)
        assert summary["on_time"] == sum(outcome["met_deadline"] for outcome in assigned)
        assert summary["late"] == len(assigned) - summary["on_time"]
        assert Decimal(summary["simulated_paid_worker_hours"]) == sum(
            (Decimal(outcome["simulated_paid_worker_hours"]) for outcome in assigned), Decimal(0)
        )
    return {"independent_numeric_checks": 4, "receipt_sha256": digest(result),
            "fictional_benchmark_jobs": 12, "benchmark_sha256": digest(benchmark)}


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
