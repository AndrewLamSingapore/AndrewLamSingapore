"""Select only public-source candidate diffs and dependency manifests from pinned CI evidence.

No raw logs, JUnit, credentials, runtime configuration, DBs, archives or generated binaries.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT=Path("candidate-inputs")
OUT=Path("docs/qualification/candidates/20261209")
OUT.mkdir(parents=True,exist_ok=True)
entries=[]
secret=re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|https?://[^/\s:@]+:[^/\s@]+@)")
def retain(src,destination,run,artifact,expected=None):
    assert src.is_file() and not src.is_symlink(),str(src)
    data=src.read_bytes()
    assert len(data)<=5_000_000
    text=data.decode("utf-8")
    assert not secret.search(text),"Unexpected credential-shaped literal in selected input"
    digest=hashlib.sha256(data).hexdigest()
    if expected:assert digest==expected,(str(src),digest)
    dest=OUT/destination
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    entries.append({"path":str(destination),"sha256":digest,"bytes":len(data),"run":run,"artifact":artifact})

# Select exact accepted patch bytes. Verify the original ORQEVIA checksum.
base=ROOT/"orqevia"
expected=(base/"integrated.patch.sha256").read_text().split()[0]
retain(base/"integrated.patch","orqevia/integrated.patch",48215576827,16241119864,expected)
retain(ROOT/"portal"/"candidate.patch","the-portal/rendering.patch",48214079815,16242077176)
retain(ROOT/"living"/"candidate.patch","the-portal/living-rendering.patch",48214851678,16241309429)

# Exact manifests previously verified by the clean dependency comparison.
for variant,package_hash,lock_hash in (
    ("studio-experimental","9f9e071ed96d1977ac6be11926a122b5e2cba534ce9eb6e3761bf26cc22acd9f","1aee972087b5d69bedc8a79e04c1b06b1c57224adac2a59993cb404f0ed5c1ed"),
    ("velyqua","fce8e6c10dc78cb019803c20491c93a15df3a9042e1162f5613f3b4dc06b6416","8cd4c098960f8926a9a43a0cdeb34c02eaae9492298f19cada419a003846d7bd"),
):
    for name,expected in (("package.json",package_hash),("package-lock.json",lock_hash)):
        hits=list((ROOT/"dependencies").rglob(variant+"/"+name))
        assert len(hits)==1,(variant,name,len(hits))
        parsed=json.loads(hits[0].read_text())
        assert isinstance(parsed,dict)
        # Archive under .json.txt to avoid treating evidence as installable
        # manifests or triggering package tooling in this repository.
        retain(hits[0],f"{variant}/{name}.txt",48208929491,16240815570,expected)
assert len(entries)==7
index={"scope":"Exact selected candidate evidence; not installable project manifests or release authorization. Prior source-only qualification, no production changes.","entries":entries}
(OUT/"index.json").write_text(json.dumps(index,indent=2)+"\n")
for e in entries:
    assert hashlib.sha256((OUT/e["path"]).read_bytes()).hexdigest()==e["sha256"]
print("DURABLE_CANDIDATE_ARCHIVE",json.dumps(index),flush=True)
