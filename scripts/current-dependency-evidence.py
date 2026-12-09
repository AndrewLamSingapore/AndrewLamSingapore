"""Reproducible public source dependency observation; never install or execute target code."""
import datetime
import hashlib
import json
import re
import subprocess
import tempfile
import tomllib
import urllib.request
from pathlib import Path

# Current source snapshot, not a claim that every revision is live.
PINS = {
    "authority-engine": ("67e0930e2ec99dea3f4b72a07939aa6c58b9d00d", ["", "studio"]),
    "velyqua": ("b84c5b32f8a1d3fdad18e196d1e3494cf562f711", [""]),
    "velyqua-website": ("35e382a3fc79debd8f18c5450d8d0a8f2fd105f7", [""]),
    "the-portal": ("b526b929da5aea01abf7ba9f2603d9f6c31f0fd8", [""]),
    "living-worlds": ("f0197c3ece60123a4fdc437f8ffc1c5d68878350", [""]),
    "sky-tablet": ("8762da2346e1b963704dc9c321ea1b9e521d8cb1", [""]),
    "maxwell-operations-toolkit": ("9c60b839cabdd2a704a27c5a850a8a4755affe43", []),
    "orqevia": ("88ac6388a82a93efa8c4129098c3c1175bd27664", []),
}
ORQEVIA_REQUIREMENTS = [
    "requirements-local-intelligence-onnx-export.txt",
    "requirements-local-intelligence-onnx-runtime.txt",
    "requirements-local-intelligence.txt",
    "requirements-postgres.txt",
    "requirements-sandbox.txt",
    "requirements.pip-security.txt",
    "requirements.txt",
]
rows = []
def get(repo, path, row):
    sha = PINS[repo][0]
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/AndrewLamSingapore/{repo}/{sha}/{path}", timeout=30) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("manifest too large")
    row.setdefault("manifest_sha256", {})[path] = hashlib.sha256(data).hexdigest()
    return data

def observe(repo, target, fn):
    row = {"repository":repo, "revision":PINS[repo][0], "target":target, "status":"incomplete"}
    try:
        fn(row)
        row["status"] = "observed"
    except Exception as error:
        row["error"] = type(error).__name__ + ": " + str(error)[:350]
    rows.append(row)
    print("DEPENDENCY_OBSERVATION", json.dumps(row, sort_keys=True), flush=True)

def npm(repo, root, row):
    prefix = root + "/" if root else ""
    with tempfile.TemporaryDirectory() as tmp:
        for file in ("package.json", "package-lock.json"):
            (Path(tmp)/file).write_bytes(get(repo, prefix+file, row))
        lock = json.loads((Path(tmp)/"package-lock.json").read_bytes())
        if not isinstance(lock.get("packages"), dict):
            raise ValueError("unsupported lock format")
        row["lock_package_entries"] = max(0,len(lock["packages"])-1)
        row["scopes"] = {}
        for scope, extra in [("all", []), ("runtime", ["--omit=dev"])]:
            result = subprocess.run(
                ["npm","audit","--json","--package-lock-only","--ignore-scripts","--registry=https://registry.npmjs.org/","--audit-level=low",*extra],
                cwd=tmp,capture_output=True,text=True,timeout=120,
            )
            payload = json.loads(result.stdout)
            if result.returncode not in (0,1) or "error" in payload or not isinstance(payload.get("vulnerabilities"),dict) or "metadata" not in payload:
                raise ValueError("npm audit response incomplete for "+scope)
            counts = payload["metadata"]["vulnerabilities"]
            findings = [
                {"package":name,"severity":entry.get("severity"),"range":entry.get("range"),
                 "advisories":[{"id":v.get("source"),"title":v.get("title"),"url":v.get("url")} for v in entry.get("via",[]) if isinstance(v,dict)],
                 "fix_available":entry.get("fixAvailable")}
                for name,entry in sorted(payload["vulnerabilities"].items())
            ]
            row["scopes"][scope] = {"counts":counts,"findings":findings}

def osv(pairs):
    pairs = sorted(set(pairs))
    findings = []
    for i in range(0,len(pairs),50):
        batch = pairs[i:i+50]
        body = {"queries":[{"package":{"name":n,"ecosystem":"PyPI"},"version":v} for n,v in batch]}
        req = urllib.request.Request("https://api.osv.dev/v1/querybatch",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=45) as response:
            results = json.load(response)["results"]
        if len(results) != len(batch):
            raise ValueError("OSV returned incomplete batch")
        for (name,version),result in zip(batch,results,strict=True):
            if result.get("next_page_token"):
                raise ValueError("OSV pagination required; incomplete response")
            for advisory in result.get("vulns",[]):
                findings.append({"package":name,"version":version,"advisory":advisory["id"]})
    return {"exact_pairs":len(pairs),"findings":findings}

def orqevia(row):
    data = tomllib.loads(get("orqevia","uv.lock",row).decode())
    pairs = set()
    for package in data["package"]:
        source = package.get("source",{})
        if source.get("registry","").rstrip("/") == "https://pypi.org/simple":
            pairs.add((package["name"],package["version"]))
        elif not ("virtual" in source and package["name"]=="orqevia-runtime-toolchain"):
            raise ValueError("unsupported uv package source")
    if not pairs:
        raise ValueError("empty uv lock inventory")
    row["uv_lock"] = osv(pairs)
    requirements = set()
    unresolved = []
    for path in ORQEVIA_REQUIREMENTS:
        for line in get("orqevia",path,row).decode().splitlines():
            line = line.split("#",1)[0].strip()
            if not line:
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([A-Za-z0-9_.+!-]+)(?:\s*;.*)?",line)
            if match:
                requirements.add(match.groups())
            else:
                # Do not print arbitrary manifest lines or possible credentials.
                unresolved.append({"file":path,"kind":"include/range/option/other unexpanded"})
    row["requirements_exact_pins"] = osv(requirements)
    row["requirements_unresolved_count"] = len(unresolved)
    row["requirements_unresolved"] = unresolved
    row["qualification"] = "Partial for independent pip deployments: exact direct pins only; ranges and transitive resolution not inferred."

def maxwell(row):
    data = tomllib.loads(get("maxwell-operations-toolkit","pyproject.toml",row).decode())
    if data["project"]["dependencies"] != [] or data["project"].get("optional-dependencies"):
        raise ValueError("new runtime dependency inventory requires audit")
    row["declared_runtime_dependencies"] = 0
    row["qualification"] = "No declared Python runtime dependencies; unpinned build tooling, Python standard library and environment outside this check."

for repo,(_,roots) in PINS.items():
    for root in roots:
        observe(repo, (root+"/" if root else "")+"package-lock.json", lambda row,repo=repo,root=root:npm(repo,root,row))
observe("orqevia","uv.lock and requirements manifests",orqevia)
observe("maxwell-operations-toolkit","pyproject.toml",maxwell)
report = {
    "observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "scope":"Exact public source pins; npm registry and OSV known advisories. No target code execution, installation, private data, production calls, Vercel operations, source vulnerability scan or comprehensive certification. Historical coursework excluded.",
    "targets":len(rows),
    "observed":sum(row["status"]=="observed" for row in rows),
    "rows":rows,
}
Path("current-dependency-evidence.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("DEPENDENCY_EVIDENCE_SUMMARY",json.dumps({k:report[k] for k in ("targets","observed")}),flush=True)
# A successful workflow means the advisory observation completed, not zero findings.
if report["targets"] != 9 or report["observed"] != 9:
    raise SystemExit("Incomplete dependency evidence")
