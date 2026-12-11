"""Paired, synthetic-friendly evaluation. Never a release or status authority."""
import argparse
import json
import math
import re
from pathlib import Path
from statistics import median

OWNERS = frozenset(("AndrewLamSingapore", "authority-engine", "lam-flask-portfolio",
    "living-worlds", "maxwell-operations-toolkit", "orqevia", "sky-tablet",
    "the-portal", "velyqua", "velyqua-website"))
SHA = re.compile(r"[0-9a-f]{40}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    require(type(value) in (float, int), "expected numeric value")
    try:
        valid = math.isfinite(value)
    except OverflowError:
        valid = False
    require(valid, "non-finite or out-of-range number")
    return value


def identifier(value):
    require(isinstance(value, str) and bool(value.strip()), "missing identifier")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def keys(value, expected):
    require(isinstance(value, dict) and set(value) == set(expected),
            "unexpected or missing fields")


def evaluate(plan, observations):
    keys(plan, ("repository", "baseline_sha", "candidate_sha", "metric",
                "direction", "min_cases", "min_median_gain", "max_case_regression", "case_ids"))
    keys(observations, ("repository", "baseline_sha", "candidate_sha", "metric", "cases"))
    require(isinstance(plan["repository"], str) and plan["repository"] in OWNERS,
            "unknown owning repository")
    for field in ("repository", "baseline_sha", "candidate_sha", "metric"):
        require(plan[field] == observations[field], "observation binding mismatch: " + field)
    for field in ("baseline_sha", "candidate_sha"):
        require(isinstance(plan[field], str) and SHA.fullmatch(plan[field]),
                "expected full source revision")
    require(plan["baseline_sha"] != plan["candidate_sha"], "identical revisions")
    identifier(plan["metric"])
    require(plan["direction"] in ("higher", "lower"), "invalid metric direction")
    require(type(plan["min_cases"]) is int and plan["min_cases"] > 0, "invalid minimum count")
    target = number(plan["min_median_gain"])
    regression_limit = number(plan["max_case_regression"])
    require(target > 0 and regression_limit >= 0, "invalid improvement or regression threshold")
    require(isinstance(plan["case_ids"], list), "expected preregistered case list")
    expected = [identifier(case) for case in plan["case_ids"]]
    require(len(expected) == len(set(expected)) and len(expected) >= plan["min_cases"],
            "duplicate or insufficient planned cases")
    require(isinstance(observations["cases"], list), "expected paired observations")
    gains = {}
    violations = []
    for row in observations["cases"]:
        keys(row, ("id", "baseline", "candidate", "guard_violation"))
        case = identifier(row["id"])
        require(case not in gains and case in expected, "duplicate or unplanned case")
        b, c = number(row["baseline"]), number(row["candidate"])
        require(type(row["guard_violation"]) is bool, "explicit boolean guard flag required")
        gains[case] = number(c - b if plan["direction"] == "higher" else b - c)
        if row["guard_violation"]:
            violations.append(case)
    require(set(gains) == set(expected), "missing planned cases")
    median_gain = number(median(gains.values()))
    worst_gain = min(gains.values())
    failures = []
    if median_gain < target:
        failures.append("median_gain_below_target")
    if worst_gain < -regression_limit:
        failures.append("case_regression_above_limit")
    if violations:
        failures.append("reported_guard_violation")
    return {"repository": plan["repository"], "baseline_sha": plan["baseline_sha"],
            "candidate_sha": plan["candidate_sha"], "metric": plan["metric"],
            "case_count": len(gains), "median_gain": median_gain, "worst_gain": worst_gain,
            "guard_violation_cases": sorted(violations), "failures": failures,
            "result": "CANDIDATE_CRITERIA_MET" if not failures else "CANDIDATE_CRITERIA_NOT_MET",
            "limitations": "Caller-supplied paired values only; no proof of preregistration, "
                           "measurement integrity, independent review, deployment or release authority."}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("observations")
    args = parser.parse_args()
    try:
        result = evaluate(read_json(args.plan), read_json(args.observations))
    except (ValueError, OSError, OverflowError, TypeError) as exc:
        parser.exit(2, "Invalid evaluation input: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if not result["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
