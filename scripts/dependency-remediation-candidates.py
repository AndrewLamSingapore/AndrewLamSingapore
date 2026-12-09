"""Stage dependency-only candidate lockfiles in a disposable runner; never install target code."""
import datetime
import hashlib
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path

TARGETS = {
    "authority-studio": ("authority-engine","67e0930e2ec99dea3f4b72a07939aa6c58b9d00d","studio/"),
    "velyqua": ("velyqua","b84c5b32f8a1d3fdad18e196d1e3494cf562f711",""),
}
OUT = Path("dependency-remediation-candidates")
OUT.mkdir(exist_ok=True)
flags = ["--json","--package-lock-only","--ignore-scripts","--registry=https://registry.npmjs.org/","--audit-level=low"]
def audit(root, scope):
    args = ["npm","audit",*flags]
    if scope == "runtime":
        args.append("--omit=dev")
    result = subprocess.run(args,cwd=root,capture_output=True,text=True,timeout=120)
    payload = json.loads(result.stdout)
    if result.returncode not in (0,1) or "error" in payload or not isinstance(payload.get("vulnerabilities"),dict) or not isinstance(payload.get("metadata",{}).get("vulnerabilities"),dict):
        raise ValueError("incomplete advisory response")
    return payload

reports = []
for key,(repo,revision,prefix) in TARGETS.items():
    entry={"target":key,"repo":repo,"revision":revision,"status":"incomplete"}
    target=OUT/key
    target.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            for name in ("package.json","package-lock.json"):
                url=f"https://raw.githubusercontent.com/AndrewLamSingapore/{repo}/{revision}/{prefix}{name}"
                with urllib.request.urlopen(url,timeout=30) as response:
                    data=response.read(8_000_001)
                if len(data)>8_000_000:
                    raise ValueError("manifest too large")
                (root/name).write_bytes(data)
                (target/("original-"+name)).write_bytes(data)
            entry["before"]={scope:audit(root,scope) for scope in ("all","runtime")}
            # Never use --force, major downgrades, or install scripts. This is a candidate only.
            fixed=subprocess.run(["npm","audit","fix",*flags],cwd=root,capture_output=True,text=True,timeout=300)
            fix_result=json.loads(fixed.stdout)
            if fixed.returncode not in (0,1) or "error" in fix_result:
                raise ValueError("compatible npm audit fix did not complete")
            entry["after"]={scope:audit(root,scope) for scope in ("all","runtime")}
            entry["manifest_changed"]=(root/"package.json").read_bytes()!=(target/"original-package.json").read_bytes()
            entry["candidate_sha256"]={}
            for name in ("package.json","package-lock.json"):
                data=(root/name).read_bytes()
                (target/name).write_bytes(data)
                entry["candidate_sha256"][name]=hashlib.sha256(data).hexdigest()
            entry["status"]="observed"
            entry["qualification"]="Candidate manifests only. Exact product tests, reviewed dependency changes and release qualification remain mandatory."
    except Exception as error:
        entry["error"]=type(error).__name__+": "+str(error)[:300]
    reports.append(entry)
    print("DEPENDENCY_CANDIDATE",json.dumps({k:v for k,v in entry.items() if k not in ("before","after")} | {name:{scope:payload["metadata"]["vulnerabilities"] for scope,payload in entry.get(name,{}).items()} for name in ("before","after")}),flush=True)
report={"observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"reports":reports}
(OUT/"report.json").write_text(json.dumps(report,indent=2))
if any(entry["status"]!="observed" for entry in reports):
    raise SystemExit("Incomplete candidate generation")
