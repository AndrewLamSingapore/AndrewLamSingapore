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
    "AndrewLamSingapore": ("cd8a3ceabea2cce97209834fffc7cdbeefa8cbc0", []),
    "authority-engine": ("b089885e3929b149bc1bdeb1261223fb5c5919d7", ["", "studio"]),
    "velyqua": ("cf30761a7885c87f119bb7cfdaed0102b81109be", [""]),
    "velyqua-website": ("d10e6d574e47ca231421e977a465a32395fc1332", [""]),
    "the-portal": ("ee875303171a7dfb1392d24a797216ee20e1b898", [""]),
    "living-worlds": ("5395fc5503b34e642685ef8781b12eee276b23a5", [""]),
    "sky-tablet": ("dc5fcf60b8d82423ae95d3b79356e8d2e340e7c6", [""]),
    "maxwell-operations-toolkit": ("aec2a86aa6c9db33577fec3274e8c8751fdbe3c0", []),
    "orqevia": ("8ba5f47a8f4634c59fa9d42d3c6e64a6b0ae59bf", []),
    "lam-flask-portfolio": ("c1a4ec7629f7f4913a5257373834b3c09af712aa", []),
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
    sha = row['revision']
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/AndrewLamSingapore/{repo}/{sha}/{path}", timeout=30) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("manifest too large")
    row.setdefault("manifest_sha256", {})[path] = hashlib.sha256(data).hexdigest()
    return data

def observe(repo, target, fn, revision=None):
    row = {"repository":repo, "revision":revision or PINS[repo][0], "target":target, "status":"incomplete"}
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

def osv(pairs, ecosystem="PyPI"):
    pairs = sorted(set(pairs))
    findings = []
    for i in range(0,len(pairs),50):
        batch = pairs[i:i+50]
        body = {"queries":[{"package":{"name":n,"ecosystem":ecosystem},"version":v} for n,v in batch]}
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

def pwa_lock(row):
    # The tracked pnpm v9 stream contains a package-manager document and an
    # application document. Enumerate both packages sections without installing.
    manifest = json.loads(get("orqevia","clients/pwa/package.json",row))
    source = get("orqevia","clients/pwa/pnpm-lock.yaml",row).decode()
    pairs = set()
    sections = 0
    inside = False
    for line in source.splitlines():
        if line == "packages:":
            sections += 1
            inside = True
            continue
        if line and not line[0].isspace():
            inside = False
        if not inside or not re.match(r"^  \S",line):
            continue
        match = re.fullmatch(r"  (?:'([^']+)'|([^'\s]+)):\s*(?:\{\})?",line)
        if not match:
            raise ValueError("unsupported pnpm package key format")
        key = match.group(1) or match.group(2)
        name, sep, version = key.rpartition("@")
        if not sep or not re.fullmatch(r"(?:@[a-zA-Z0-9_.-]+/)?[a-zA-Z0-9_.-]+",name) or not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][a-zA-Z0-9.+-]+)?",version):
            raise ValueError("unsupported pnpm package identity")
        pairs.add((name,version))
    if sections != 2 or not pairs:
        raise ValueError("unexpected pnpm package document inventory")
    declared = {**manifest.get("dependencies",{}),**manifest.get("devDependencies",{})}
    manager,version = manifest["packageManager"].split("@",1)
    declared[manager] = version
    if not set(declared.items()) <= pairs:
        raise ValueError("declared dependency absent from exact lock inventory")
    row["pnpm_exact_pairs"] = osv(pairs,"npm")
    row["qualification"] = "Exact registry package/version identities from both tracked package sections; not installed or resolved-platform verification."

def dependency_free_tools(row):
    repo = "AndrewLamSingapore"
    manifest = json.loads(get(repo,"portfolio-contracts/package.json",row))
    lock = json.loads(get(repo,"portfolio-contracts/package-lock.json",row))
    project = tomllib.loads(get(repo,"engineering/python/lam-core/pyproject.toml",row).decode())
    if any(manifest.get(k) for k in ("dependencies","devDependencies","optionalDependencies","peerDependencies")) or set(lock["packages"]) != {""} or project["project"]["dependencies"] != [] or project["project"].get("optional-dependencies"):
        raise ValueError("foundation dependency inventory changed")
    row["declared_runtime_dependencies"] = 0
    row["manifest_lock_version_match"] = manifest["version"] == lock["version"] == lock["packages"][""]["version"]
    row["qualification"] = "Dependency-free active contract and Python foundation tools; archived release candidates and Python build tooling excluded."

def maxwell(row):
    data = tomllib.loads(get("maxwell-operations-toolkit","pyproject.toml",row).decode())
    if data["project"]["dependencies"] != [] or data["project"].get("optional-dependencies"):
        raise ValueError("new runtime dependency inventory requires audit")
    row["declared_runtime_dependencies"] = 0
    row["qualification"] = "No declared Python runtime dependencies; unpinned build tooling, Python standard library and environment outside this check."

def flask_coursework(row):
    pins = set()
    unresolved = []
    for path in ("requirements.txt", "requirements-container.txt", "requirements-dev.txt"):
        for line in get("lam-flask-portfolio",path,row).decode().splitlines():
            line = line.split("#",1)[0].strip()
            if not line or line == "-r requirements.txt":
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)",line)
            if match:
                pins.add(match.groups())
            else:
                unresolved.append({"file":path,"kind":"range/option/other unexpanded"})
    row["requirements_exact_pins"] = osv(pins)
    row["requirements_unresolved_count"] = len(unresolved)
    row["requirements_unresolved"] = unresolved
    row["qualification"] = "Partial: ranges and transitive dependencies require a resolved environment inventory."

for repo,(_,roots) in PINS.items():
    for root in roots:
        observe(repo, (root+"/" if root else "")+"package-lock.json", lambda row,repo=repo,root=root:npm(repo,root,row))
observe("orqevia","uv.lock and requirements manifests",orqevia)
observe("orqevia","clients/pwa/pnpm-lock.yaml",pwa_lock)
observe("AndrewLamSingapore","active contract and Python foundation manifests",dependency_free_tools)
observe("maxwell-operations-toolkit","pyproject.toml",maxwell)
observe("lam-flask-portfolio","requirements manifests",flask_coursework)
# Recheck the actual proposed product lockfiles, separately from the main snapshots.
for repo,revision,root in (
    ("authority-engine","395b31a8c5d51951a586cdd53dfc400166ff3442",""),
    ("authority-engine","395b31a8c5d51951a586cdd53dfc400166ff3442","studio"),
    ("velyqua","7cb56f56b6b334fea69e2690b62acfb3806c95e4",""),
):
    observe(repo,"candidate:"+root+"/package-lock.json",lambda row,repo=repo,root=root:npm(repo,root,row),revision=revision)
report = {
    "observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "scope":"Exact public source pins; npm registry and OSV known advisories. No target code execution, installation, private data, production calls, Vercel operations, source vulnerability scan or comprehensive certification. Coursework ranges are explicitly unresolved.",
    "targets":len(rows),
    "explicit_exclusions":["Archived profile release-candidate manifests","Python build tooling and unresolved ranges/transitives","Sky Tablet locally qualified lam-core wheel (not a PyPI release claim)","Remote browser/Edge imports and vendored assets","Container OS packages and CI action supply chain","ORQEVIA Dell dependency-free client manifest not independently qualified here"],
    "observed":sum(row["status"]=="observed" for row in rows),
    "rows":rows,
}
Path("current-dependency-evidence.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("DEPENDENCY_EVIDENCE_SUMMARY",json.dumps({k:report[k] for k in ("targets","observed")}),flush=True)
# A successful workflow means the advisory observation completed, not zero findings.
if report["targets"] != 15 or report["observed"] != 15:
    raise SystemExit("Incomplete dependency evidence")

# The main-snapshot audit is observational; proposed fixes must also clear the advisory gate.
candidates = [row for row in rows if row["target"].startswith("candidate:")]
if len(candidates) != 3 or any(row["scopes"][scope]["counts"]["total"] != 0 for row in candidates for scope in ("all","runtime")):
    raise SystemExit("Candidate advisory gate not cleared")
