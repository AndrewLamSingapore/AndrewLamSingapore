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
    "AndrewLamSingapore": ("eac285100e11d61adeac58aef4040b4ab1339b10", []),
    "authority-engine": ("3b37122d62a81c6f580f1bcb7cd8689ca5bbd87b", ["", "studio"]),
    "velyqua": ("1aee4d6e614464c96b54fdfc6f8b568718682399", [""]),
    "velyqua-website": ("e133f94f51f8aff21a6d5f1f65f7f01bbdde896a", [""]),
    "the-portal": ("260814f1a58ab9b53e62b50581a183cb902652bc", [""]),
    "living-worlds": ("29e0741d179f5fd2b4ad51cfe89a9e70f651981c", [""]),
    "sky-tablet": ("c5b4ae56cfc50c556254c0fc23cf05caf0f0cafc", [""]),
    "maxwell-operations-toolkit": ("4a58324b21aa14fe5efa2327c4ad82cb7d1f7a6d", []),
    "orqevia": ("eb91007af9fe2f2e15098368ffe6e76e4a95b8c2", []),
    "lam-flask-portfolio": ("22174ed628807626cc5d249b38406ae8a3ffa3c2", []),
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

def python_lock(path, row):
    pairs = set()
    for line in get("orqevia", path, row).decode().splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)(?: --hash=sha256:[a-f0-9]{64})*", line)
        if not match:
            raise ValueError("unsupported Python lock entry")
        pairs.add(match.groups())
    if not pairs:
        raise ValueError("empty Python lock inventory")
    row["locked_pairs"] = osv(pairs)
    row["qualification"] = "Exact recorded package/version pairs; artifact authenticity and actual installed environment not inferred."

def pwa_lock(row):
    # This pinned pnpm v9 multi-document format has flat exact package keys.
    # Refuse schema drift rather than silently omitting entries.
    content = get("orqevia", "clients/pwa/pnpm-lock.yaml", row).decode()
    docs = [doc for doc in re.split(r"^---[ \t]*$", content, flags=re.M) if doc.strip()]
    if len(docs) != 2:
        raise ValueError("unexpected pnpm document count")
    pairs = set()
    for doc in docs:
        if not re.search(r"^lockfileVersion: '9\.0'$", doc, re.M):
            raise ValueError("unsupported pnpm lock version")
        section = re.search(r"^packages:\s*\n(.*?)^snapshots:", doc, re.M | re.S)
        if not section:
            raise ValueError("missing pnpm package inventory")
        keys = set()
        entries = re.split(r"^  (?=\S)", section.group(1), flags=re.M)
        if entries[0].strip():
            raise ValueError("unexpected pnpm package preamble")
        for entry in entries[1:]:
            header, _, details = entry.partition("\n")
            match = re.fullmatch(r"'?(@?[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?)@([0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?)'?:", header)
            if not match or not re.search(r"^    resolution: \{integrity: sha512-[A-Za-z0-9+/=]+\}$", details, re.M):
                raise ValueError("unsupported pnpm package entry")
            pair = match.groups()
            if pair in keys:
                raise ValueError("duplicate pnpm package entry")
            keys.add(pair)
        if not keys:
            raise ValueError("empty pnpm package document")
        pairs.update(keys)
    manifest = json.loads(get("orqevia", "clients/pwa/package.json", row))
    direct = {(name, version) for section in ("dependencies", "devDependencies", "optionalDependencies") for name, version in manifest.get(section, {}).items()}
    manager = tuple(manifest["packageManager"].rsplit("@", 1))
    if not (direct | {manager}) <= pairs:
        raise ValueError("pnpm manifest exact pins missing from lock")
    row["locked_pairs"] = osv(pairs, "npm")
    row["qualification"] = "All exact package entries across both committed pnpm documents, including package-manager packages; no install or runtime reachability inference."

def dependency_free_python(row):
    data = tomllib.loads(get(row["repository"],row["target"],row).decode())
    project = data["project"]
    if project["dependencies"] != [] or project.get("optional-dependencies") or {"dependencies", "optional-dependencies"} & set(project.get("dynamic", [])):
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
for path in ("requirements-local-intelligence.lock", "requirements.runtime-overlay-linux.lock"):
    observe("orqevia", path, lambda row,path=path:python_lock(path,row))
observe("orqevia","clients/pwa/pnpm-lock.yaml",pwa_lock)
observe("maxwell-operations-toolkit","pyproject.toml",dependency_free_python)
observe("AndrewLamSingapore","engineering/python/lam-core/pyproject.toml",dependency_free_python)
observe("lam-flask-portfolio","requirements manifests",flask_coursework)
report = {
    "observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "scope":"Exact public source pins; npm registry and OSV known advisories. No target code execution, installation, private data, production calls, Vercel operations, source vulnerability scan or comprehensive certification. Coursework is pinned to the observed main revision; ranges are explicitly unresolved. ORQEVIA PWA and both Python lock inventories are now included; Sky Tablet local wheel pilot, shared contracts package (separately checked dependency-free), unlisted build toolchains and historical release candidates remain outside this advisory observation.",
    "targets":len(rows),
    "observed":sum(row["status"]=="observed" for row in rows),
    "rows":rows,
}
Path("current-dependency-evidence.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("DEPENDENCY_EVIDENCE_SUMMARY",json.dumps({k:report[k] for k in ("targets","observed")}),flush=True)
# A successful workflow means the advisory observation completed, not zero findings.
if report["targets"] != 14 or report["observed"] != 14:
    raise SystemExit("Incomplete dependency evidence")
