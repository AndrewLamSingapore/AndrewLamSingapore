"""Evaluate narrowly scoped transitive dependency candidates; no product repository writes."""
import copy
import datetime
import hashlib
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path

OUT = Path("scoped-dependency-evidence")
OUT.mkdir(exist_ok=True)
PINS = {
    "studio": ("authority-engine","67e0930e2ec99dea3f4b72a07939aa6c58b9d00d","studio/"),
    "velyqua": ("velyqua","b84c5b32f8a1d3fdad18e196d1e3494cf562f711",""),
}
COMMON = ["--package-lock-only","--ignore-scripts","--registry=https://registry.npmjs.org/"]
def run(root,args,timeout=240,allowed=(0,)):
    result = subprocess.run(["npm",*args],cwd=root,text=True,capture_output=True,timeout=timeout)
    if result.returncode not in allowed:
        raise ValueError("npm "+args[0]+" exited "+str(result.returncode)+": "+result.stderr[-700:])
    return result
def audit(root):
    scopes={}
    for scope,extra in [("all",[]),("runtime",["--omit=dev"])]:
        result=run(root,["audit","--json","--audit-level=low",*COMMON,*extra],allowed=(0,1))
        payload=json.loads(result.stdout)
        if "error" in payload or not isinstance(payload.get("vulnerabilities"),dict):
            raise ValueError("incomplete audit")
        scopes[scope]=payload
    return scopes

def read_source(key,root):
    repo,sha,prefix=PINS[key]
    for file in ("package.json","package-lock.json"):
        with urllib.request.urlopen(f"https://raw.githubusercontent.com/AndrewLamSingapore/{repo}/{sha}/{prefix}{file}",timeout=30) as r:
            data=r.read(8_000_001)
        if len(data)>8_000_000:
            raise ValueError("manifest too large")
        (root/file).write_bytes(data)

def set_override(manifest,parent,name,version):
    root=manifest.setdefault("overrides",{})
    item=root.setdefault(parent,{})
    if not isinstance(item,dict):
        raise ValueError("existing override shape requires review: "+parent)
    item[name]=version

def evaluate(key,variant,overrides):
    row={"target":key,"variant":variant,"revision":PINS[key][1],"status":"incomplete","overrides":overrides}
    dest=OUT/(key+"-"+variant)
    dest.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            read_source(key,root)
            # First reproduce compatible lock-only fix; no --force.
            result=run(root,["audit","fix","--json",*COMMON],allowed=(0,1))
            if "error" in json.loads(result.stdout):
                raise ValueError("initial compatible fix incomplete")
            row["before"]=audit(root)
            manifest=json.loads((root/"package.json").read_text())
            for parent,name,version in overrides:
                set_override(manifest,parent,name,version)
            (root/"package.json").write_text(json.dumps(manifest,indent=2)+"\n")
            run(root,["install",*COMMON,"--no-audit","--no-fund"])
            row["after"]=audit(root)
            lock=json.loads((root/"package-lock.json").read_text())
            relevant={name for _,name,_ in overrides}
            row["resolved_versions"]={path:data.get("version") for path,data in lock.get("packages",{}).items() if path.split("node_modules/")[-1] in relevant}
            row["sha256"]={}
            for file in ("package.json","package-lock.json"):
                data=(root/file).read_bytes()
                (dest/file).write_bytes(data)
                row["sha256"][file]=hashlib.sha256(data).hexdigest()
            row["status"]="observed"
            row["qualification"]="Dependency-resolution and advisory evidence only. Explicit major transitive changes, if any, require API compatibility review and product build/tests."
    except Exception as error:
        row["error"]=type(error).__name__+": "+str(error)[:900]
    (dest/"report.json").write_text(json.dumps(row,indent=2))
    summary={k:v for k,v in row.items() if k not in ("before","after")}
    for name in ("before","after"):
        summary[name]={scope:payload["metadata"]["vulnerabilities"] for scope,payload in row.get(name,{}).items()}
    print("SCOPED_DEPENDENCY_CANDIDATE",json.dumps(summary),flush=True)
    return row

same_major=[
    ("@module-federation/dts-plugin","ws","8.23.1"),
    ("@vercel/frameworks","js-yaml","3.15.2"),
    ("@vercel/frameworks","smol-toml","1.9.1"),
]
# Separate experimental candidate: cross-major transitive updates are not release-approved.
extended=same_major+[
    ("@oclif/core","minimatch","11.0.12"),
    ("skills","tar","8.1.5"),
]
rows=[
    evaluate("studio","same-major",same_major),
    evaluate("studio","extended-experimental",extended),
    evaluate("velyqua","minimatch",[("@expo/fingerprint","minimatch","11.0.12")]),
]
report={"observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"rows":rows}
(OUT/"report.json").write_text(json.dumps(report,indent=2))
if any(row["status"]!="observed" for row in rows):
    raise SystemExit("Some candidate resolutions incomplete; evidence retained.")
