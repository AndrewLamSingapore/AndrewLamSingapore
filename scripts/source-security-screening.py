"""Conservative, read-only static source screening. Reports locations, never matching values."""
import ast
import collections
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

root=Path(sys.argv[1]).resolve()
repo=sys.argv[2]
revision=sys.argv[3]
out=Path(sys.argv[4])
assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()==revision
tracked=subprocess.check_output(["git","-C",str(root),"ls-files","-z"]).decode("utf-8","surrogateescape").split("\0")
findings=[]
skips=collections.Counter()
files=collections.Counter()
parse_failures=[]
coverage=[]

def exclude(path,reason):
    skips[reason]+=1
    coverage.append({"path":path,"status":"excluded","reason":reason})
# Match locations only. These patterns are review indicators, not proof of exploitability.
rules={
 "js-dynamic-evaluation":re.compile(r"\b(?:eval|Function)\s*\("),
 "js-html-injection-sink":re.compile(r"\b(?:innerHTML|outerHTML|dangerouslySetInnerHTML|insertAdjacentHTML|document\.write)\b"),
 "js-shell-process":re.compile(r"\b(?:execSync|execFileSync|spawnSync|child_process)\b"),
 "js-cross-origin-messaging":re.compile(r"\bpostMessage\s*\("),
 "js-tls-validation-disabled":re.compile(r"\brejectUnauthorized\s*:\s*false\b|NODE_TLS_REJECT_UNAUTHORIZED\s*[:=]\s*['\"]?0"),
 "credential-shaped-literal":re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|(?<![A-Za-z0-9])sk-(?:proj-)?[A-Za-z0-9_-]{32,})"),
 "configuration-review":re.compile(r"\b(?:DEBUG\s*[:=]\s*(?:True|true)|allow_origins\s*=\s*\[\s*['\"]\*['\"]|Access-Control-Allow-Origin['\"]?\s*:\s*['\"]\*['\"])"),
}
secret_rule=rules["credential-shaped-literal"]
# Do not mistake a suffix of a URL slug or task UUID for an API key.
assert not secret_rule.search("cold-chain-risk-" + "a" * 40)
assert not secret_rule.search("task-" + "b" * 40)
assert secret_rule.search('api_key="sk-' + "c" * 40 + '"')
assert secret_rule.search('api_key="sk-proj-' + "d" * 40 + '"')
def emit(path,line,rule,scope):
    findings.append({"path":path,"line":line,"rule":rule,"scope":scope})
def scope_for(parts):
    if any(x in {"tests","test","__tests__","fixtures","examples","demo","scripts","benchmarks","labs"} for x in parts) or parts[-1].startswith("test_") or re.search(r"\.(?:spec|test)\.",parts[-1]):
        return "test-tool-demo"
    return "application-or-config"
def dotted(node):
    if isinstance(node,ast.Name):return node.id
    if isinstance(node,ast.Attribute):return dotted(node.value)+"."+node.attr
    return ""
for rel in tracked:
    if not rel:continue
    p=root/rel
    parts=Path(rel).parts
    if p.is_symlink():
        exclude(rel,"symlink");continue
    if any(x in {"node_modules",".venv","vendor","dist","build",".next","coverage","__pycache__"} for x in parts):
        exclude(rel,"generated-or-vendor-directory");continue
    if p.suffix.lower() not in {".py",".js",".mjs",".cjs",".jsx",".ts",".tsx",".html",".css",".scss",".svg",".json",".yaml",".yml",".toml",".env",".sh",".ps1",".sql",".md",".txt",".csv",".ini",".cfg",".xml",".cmd",".bat",".lock"} and not p.name.startswith(".env") and p.name not in {"Dockerfile","Makefile"}:
        exclude(rel,"outside-selected-text-types");continue
    if p.name in {"package-lock.json","pnpm-lock.yaml","yarn.lock"}:
        exclude(rel,"dependency-lock-separately-audited");continue
    if not p.is_file() or p.stat().st_size>2_000_000:
        exclude(rel,"non-file-or-size-limit");continue
    try: source=p.read_text(encoding="utf-8")
    except UnicodeError:
        exclude(rel,"non-utf8");continue
    scope=scope_for(parts)
    files[scope]+=1
    coverage.append({"path":rel,"status":"screened","scope":scope,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    suffix=p.suffix.lower()
    for number,line in enumerate(source.splitlines(),1):
        if secret_rule.search(line):emit(rel,number,"credential-shaped-literal",scope)
        if rules["configuration-review"].search(line):emit(rel,number,"configuration-review",scope)
        if suffix in {".js",".mjs",".cjs",".jsx",".ts",".tsx",".html"}:
            for rule,pattern in rules.items():
                if rule.startswith("js-") and pattern.search(line):emit(rel,number,rule,scope)
    if suffix!=".py":continue
    try: tree=ast.parse(source,filename=rel)
    except (SyntaxError,ValueError):
        parse_failures.append(rel);continue
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):continue
        name=dotted(node.func)
        if name in {"eval","exec","builtins.eval","builtins.exec"}:
            emit(rel,node.lineno,"python-dynamic-evaluation",scope)
        if name in {"pickle.load","pickle.loads","dill.load","dill.loads","marshal.loads","yaml.unsafe_load"}:
            emit(rel,node.lineno,"python-deserialization-review",scope)
        if name in {"os.system","os.popen"} or (name.startswith("subprocess.") and any(k.arg=="shell" and isinstance(k.value,ast.Constant) and k.value.value is True for k in node.keywords)):
            emit(rel,node.lineno,"python-shell-review",scope)
        if name.endswith((".execute",".executemany",".executescript")) and node.args and isinstance(node.args[0],(ast.JoinedStr,ast.BinOp)):
            emit(rel,node.lineno,"python-dynamic-sql-review",scope)
        if any(k.arg in {"verify","check_hostname"} and isinstance(k.value,ast.Constant) and k.value.value is False for k in node.keywords):
            emit(rel,node.lineno,"python-tls-validation-review",scope)
        if name=="ssl._create_unverified_context":
            emit(rel,node.lineno,"python-tls-validation-review",scope)
coverage.sort(key=lambda x:x["path"])
if len(coverage)!=sum(bool(path) for path in tracked) or len({item["path"] for item in coverage})!=len(coverage):
    raise SystemExit("Incomplete tracked-path coverage")
findings.sort(key=lambda x:(x["path"],x["line"],x["rule"]))
counts=collections.Counter((f["scope"],f["rule"]) for f in findings)
report={"repository":repo,"revision":revision,"scope":"Static regex/AST indicators in selected tracked code, config and documentation; not taint analysis, secret verification, reachability, history scan, private config, or vulnerability certification. No product execution. Test/tool/demo labels are heuristic. Values omitted.",
"tracked_paths":len(coverage),"path_coverage":coverage,"screened_files":dict(files),"excluded_paths":dict(skips),"python_parse_failures":parse_failures,
"indicator_counts":[{"scope":s,"rule":r,"count":n} for (s,r),n in sorted(counts.items())],"findings":findings}
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print("SOURCE_SCREEN_SUMMARY",json.dumps({k:v for k,v in report.items() if k not in {"findings","path_coverage"}}),flush=True)
if not files or parse_failures:
    raise SystemExit("Incomplete syntax coverage; inspect report")
