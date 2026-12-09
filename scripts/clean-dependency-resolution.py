"""Re-resolve isolated candidates, verify every vulnerable nested instance."""
import hashlib,json,subprocess,shutil
from pathlib import Path
BASE=Path("manifests")
OUT=Path("clean-dependency-evidence")
OUT.mkdir(exist_ok=True)
CASES=[
 ("studio-conservative","studio-same-major","2a9357c92fd68d22d461eaed4e06c3c6267c8563ce8dc89640b9a785ec6ad135","43d01d357b8b7697194f053829aa311eb0d923c57fd3e27c78c420638ea65d12"),
 ("studio-experimental","studio-extended-experimental","f6aabd1d2575c9dde96f3517e174b09864bd5fbb430005c8aef052d0a3f4856b","916da1377a419fac06d5dd036eb7aa27718c2844a9eef4f5057ee05f9c0a7a2e"),
 ("velyqua","velyqua-minimatch","252d42ffb167290aaad8952879fc7b5c2f3dd9b90b6baf02a16be4434edf6e90","4c913eebfa9afafa217419a30c163fa613b6babbcaa999ffe496b164439645ba"),
]
FLAGS=["--package-lock-only","--ignore-scripts","--registry=https://registry.npmjs.org/"]
def run(root,args,allowed=(0,)):
    r=subprocess.run(["npm",*args],cwd=root,capture_output=True,text=True,timeout=300)
    if r.returncode not in allowed: raise ValueError("npm "+args[0]+" failed: "+r.stderr[-1000:])
    return r.stdout
rows=[]
for case,source,pin,lockpin in CASES:
    row={"case":case,"status":"incomplete"}
    dest=OUT/case
    dest.mkdir(exist_ok=True)
    try:
        original=BASE/source
        for name,digest in [("package.json",pin),("package-lock.json",lockpin)]:
            assert hashlib.sha256((original/name).read_bytes()).hexdigest()==digest
        p=json.loads((original/"package.json").read_text())
        if case.startswith("studio"):
            p["dependencies"]["react"]="19.3.1"
            p["dependencies"]["react-dom"]="19.3.1"
            # No cross-major override is included in conservative case.
        else:
            p.setdefault("overrides",{}).setdefault("glob",{})["minimatch"]="11.0.12"
        (dest/"package.json").write_text(json.dumps(p,indent=2)+"\n")
        # Fresh resolution is experimental, not a minor lock-only change.
        # Do not carry forward stale nested lock entries that npm retained.
        run(dest,["install",*FLAGS,"--no-audit","--no-fund"])
        before=json.loads((original/"package-lock.json").read_text())["packages"]
        after=json.loads((dest/"package-lock.json").read_text())["packages"]
        changed=sorted(k for k in before.keys()|after.keys() if before.get(k,{}).get("version")!=after.get(k,{}).get("version"))
        row["changed_package_paths"]=len(changed)
        row["resolved"]={k:v.get("version") for k,v in after.items() if k.split("node_modules/")[-1] in {"react","react-dom","tar","smol-toml","minimatch","ws"}}
        if case.startswith("studio"):
            assert after["node_modules/react"]["version"]==after["node_modules/react-dom"]["version"]=="19.3.1"
        row["scopes"]={}
        for scope,extra in [("all",[]),("runtime",["--omit=dev"])]:
            report=json.loads(run(dest,["audit","--json","--audit-level=low",*FLAGS,*extra],(0,1)))
            if "error" in report or "vulnerabilities" not in report: raise ValueError("incomplete audit")
            row["scopes"][scope]=report["metadata"]["vulnerabilities"]
            (dest/(scope+"-audit.json")).write_text(json.dumps(report,indent=2))
        row["sha256"]={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in ["package.json","package-lock.json"]}
        row["status"]="observed"
    except Exception as e:
        row["error"]=type(e).__name__+": "+str(e)[:1100]
    rows.append(row)
    print("CLEAN_RESOLUTION",json.dumps(row),flush=True)
(OUT/"summary.json").write_text(json.dumps(rows,indent=2))
if any(r["status"]!="observed" for r in rows): raise SystemExit("Incomplete resolution; inspect evidence")
