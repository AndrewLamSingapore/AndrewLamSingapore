"""Bounded, autonomous atomic-mesh reference orchestration and source drift audit.

This is a synthetic research harness. It cannot execute domain operations, transfer
private data, change repository state, call models, or authorize production.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SPEC = importlib.util.spec_from_file_location(
    "reference_verifier", Path(__file__).with_name("verify_atomic_mesh_domains.py")
)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("reference verifier unavailable")
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)

MANIFEST = "research/atomic_mesh_domain_v1.json"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load_domains(root):
    domains = {}
    for name in V.NAMES:
        with (root / name / MANIFEST).open("rb") as stream:
            raw = stream.read(16385)
        report = V.validate(name, raw)
        domains[name] = (json.loads(raw), report["manifest_sha256"])
    V.require(len({d[0]["atom"]["id"] for d in domains.values()}) == len(V.NAMES), "duplicate atom")
    return domains


def compose(domains, inputs):
    """Evaluate exactly ten reference atoms and preserve every outcome."""
    if type(inputs) is not dict or set(inputs) != set(V.NAMES):
        return {"status": "abstained", "reason": "domain coverage mismatch", "atoms": [],
                "production_qualified": False, "execution_authority": False, "model_calls": 0}
    results = []
    for name in V.NAMES:
        manifest, sha = domains[name]
        atom = manifest["atom"]
        value = V.reference(atom["operation"], inputs[name])
        results.append({"repository": name, "atom": atom["id"], "manifest_sha256": sha,
                        "selection": "deterministic_reference", "result": value})
    values = [row["result"] for row in results]
    status = "abstained" if None in values else "rejected" if False in values else "reference_passed"
    return {"status": status, "atoms": results, "production_qualified": False,
            "execution_authority": False, "model_calls": 0}


def synthetic_suite(domains):
    fixtures = {n: {f["expected"]: f["inputs"] for f in d[0]["atom"]["fixtures"]}
                for n, d in domains.items()}
    inputs = {n: rows[True] for n, rows in fixtures.items()}
    reports = {"all_true": compose(domains, inputs)}
    V.require(reports["all_true"]["status"] == "reference_passed", "positive composition")
    for name in domains:
        for expected, status in ((False, "rejected"), (None, "abstained")):
            case = dict(inputs)
            case[name] = fixtures[name][expected]
            key = name + ":" + status
            reports[key] = compose(domains, case)
            V.require(reports[key]["status"] == status, "composition gate " + key)
    # Mixed outcomes must remain visible even when abstention dominates the summary.
    # Verify every ordered pair across independently owned domains.
    for rejected in V.NAMES:
        for abstained in V.NAMES:
            if rejected == abstained:
                continue
            case = dict(inputs)
            case[rejected] = fixtures[rejected][False]
            case[abstained] = fixtures[abstained][None]
            result = compose(domains, case)
            key = rejected + ":reject|" + abstained + ":abstain"
            V.require(result["status"] == "abstained", "mixed outcome gate " + key)
            V.require(len(result["atoms"]) == len(V.NAMES), "lost outcome " + key)
            observed = {r["repository"]: r["result"] for r in result["atoms"]}
            V.require(set(observed) == set(V.NAMES), "domain identity " + key)
            V.require(all(observed[n] is (False if n == rejected else None if n == abstained else True)
                          for n in V.NAMES), "mixed outcome preservation " + key)
            reports[key] = result
    for key, case in (("missing", {n: inputs[n] for n in V.NAMES[1:]}),
                      ("extra", dict(inputs, unexpected=[1, 2]))):
        reports[key] = compose(domains, case)
        V.require(reports[key]["status"] == "abstained", "coverage gate " + key)
    V.require(all(r["execution_authority"] is False and r["production_qualified"] is False
                  and r["model_calls"] == 0 for r in reports.values()),
              "authority or model usage")
    return {"scope": "synthetic reference composition only", "cases_passed": len(reports),
            "production_qualified": False, "reports": reports}


def fetch_public(url, limit):
    # No credentials, private data, or arbitrary user-provided destinations.
    request = Request(url, headers={"User-Agent": "atomic-mesh-public-source-audit", "Cache-Control": "no-cache"})
    for attempt in range(2):
        try:
            with urlopen(request, timeout=10) as response:
                raw = response.read(limit + 1)
                if len(raw) > limit:
                    raise ValueError("response exceeds bound")
                return raw
        except HTTPError as exc:
            if exc.code == 404 or attempt or exc.code not in (429, 500, 502, 503, 504):
                raise
        except (URLError, TimeoutError):
            if attempt:
                raise
        time.sleep(1)
    raise RuntimeError("unreachable")


def observed_revision(name, fetch):
    ref = json.loads(fetch("https://api.github.com/repos/AndrewLamSingapore/" + name +
                           "/git/ref/heads/main", 32768))
    sha = ref["object"]["sha"]
    if type(sha) is not str or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("invalid commit identity")
    return sha


def inspect_main(domains, fetch=fetch_public):
    rows = []
    for name in V.NAMES:
        row = {"repository": name, "main_revision": None, "confirmed_revision": None,
               "manifest_sha256": None,
               "expected_manifest_sha256": domains[name][1]}
        try:
            sha = observed_revision(name, fetch)
            row["main_revision"] = sha
            raw = fetch("https://raw.githubusercontent.com/AndrewLamSingapore/" + name +
                        "/" + sha + "/" + MANIFEST, 16384)
            row["manifest_sha256"] = digest(raw)
            row["status"] = ("matches_reference" if row["manifest_sha256"] ==
                             row["expected_manifest_sha256"] else "drift")
        except HTTPError as exc:
            row["status"] = "missing_or_unavailable" if exc.code == 404 else "unavailable"
            row["http_status"] = exc.code
        except (OSError, ValueError, KeyError, TypeError):
            row["status"] = "unavailable_or_invalid"
        rows.append(row)
    # Recheck matching branches after the initial sweep. A moving or inaccessible
    # branch cannot be reported as confirmed. This is not a global atomic snapshot.
    for row in rows:
        if row["status"] != "matches_reference":
            continue
        try:
            row["confirmed_revision"] = observed_revision(row["repository"], fetch)
            if row["confirmed_revision"] != row["main_revision"]:
                row["status"] = "revision_changed_during_observation"
        except HTTPError as exc:
            row["status"] = "confirmation_unavailable"
            row["http_status"] = exc.code
        except (OSError, ValueError, KeyError, TypeError):
            row["status"] = "confirmation_unavailable_or_invalid"
    return {"scope": "public main manifest observation, not runtime verification",
            "all_match": all(r["status"] == "matches_reference" for r in rows),
            "production_qualified": False, "rows": rows}


def monitor_self_test(domains):
    sha = "a" * 40
    def fake(url, limit):
        if "api.github.com" in url:
            return json.dumps({"object": {"sha": sha}}).encode()
        name = url.split("/")[4]
        return json.dumps(domains[name][0], indent=2).encode() + b"\n"
    # Reconstructed bytes are only used as test data, never as source evidence.
    fixtures = {n: (d, digest(json.dumps(d, indent=2).encode() + b"\n")) for n, (d, _) in domains.items()}
    V.require(inspect_main(fixtures, fake)["all_match"], "monitor matching gate")
    def drift(url, limit):
        if "raw.githubusercontent.com" in url and "/orqevia/" in url:
            return b"changed"
        return fake(url, limit)
    V.require(not inspect_main(fixtures, drift)["all_match"], "monitor drift gate")
    def missing(url, limit):
        if "raw.githubusercontent.com" in url and "/orqevia/" in url:
            raise HTTPError(url, 404, "missing", None, None)
        return fake(url, limit)
    V.require(not inspect_main(fixtures, missing)["all_match"], "monitor missing gate")
    def bad_ref(url, limit):
        if "api.github.com" in url and "/orqevia/" in url:
            return b'{"object":{"sha":"invalid"}}'
        return fake(url, limit)
    V.require(not inspect_main(fixtures, bad_ref)["all_match"], "monitor invalid identity gate")
    def second_read(change):
        calls = 0
        def fetch(url, limit):
            nonlocal calls
            if "api.github.com" in url and "/orqevia/" in url:
                calls += 1
                if calls == 2:
                    return change(url)
            return fake(url, limit)
        return fetch

    moved = inspect_main(fixtures, second_read(
        lambda url: json.dumps({"object": {"sha": "b" * 40}}).encode()))
    V.require(not moved["all_match"] and moved["rows"][0]["status"] ==
              "revision_changed_during_observation", "moving main gate")

    def unavailable(url):
        raise HTTPError(url, 503, "unavailable", None, None)

    lost = inspect_main(fixtures, second_read(unavailable))
    V.require(not lost["all_match"] and lost["rows"][0]["status"] ==
              "confirmation_unavailable", "confirmation unavailable gate")
    invalid = inspect_main(fixtures, second_read(lambda url: b'{"object":null}'))
    V.require(not invalid["all_match"] and invalid["rows"][0]["status"] ==
              "confirmation_unavailable_or_invalid", "confirmation invalid gate")
    return 7


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--mode", choices=("synthetic", "observe-main", "require-main"), default="synthetic")
    args = parser.parse_args()
    domains = load_domains(args.root)
    if args.mode == "synthetic":
        receipt = synthetic_suite(domains)
        receipt["monitor_tests_passed"] = monitor_self_test(domains)
    else:
        receipt = inspect_main(domains)
    print(json.dumps(receipt, sort_keys=True))
    if args.mode == "require-main" and not receipt["all_match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
