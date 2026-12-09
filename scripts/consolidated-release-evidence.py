"""Select exact consolidated source patches only; no logs, runtime configuration or data."""
import hashlib,json,re,subprocess
from pathlib import Path
root=Path("release-inputs")
out=Path("release-evidence")
out.mkdir(exist_ok=True)
cases=[
 ("velyqua", "velyqua-combined.patch","SHA256SUMS",48218571520,16244541781,"d7c7303b6c5110b856abfb41aef367e8a19d2eef",{"package.json","package-lock.json","scripts/warning-handoff.py","src/pwa.ts","scripts/prepare-pwa.cjs"}),
 ("portal","portal-combined.patch","SHA256SUMS",48218985783,16244586944,"b526b929da5aea01abf7ba9f2603d9f6c31f0fd8",{"v2.js","evidence-lab.js","living.js"}),
 ("studio","studio-combined.patch","SHA256SUMS",48235866099,16251613086,"67e0930e2ec99dea3f4b72a07939aa6c58b9d00d",{"studio/package.json","studio/package-lock.json","studio/sanity.cli.ts"}),
 ("living","living-homepage.patch","living-homepage.patch.sha256",48235789158,16252408546,"0167662cda79d0edf9b740a5eae31aef2e64f4aa",{"index.html"}),
]
secret=re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|https?://[^/\s:@]+:[^/\s@]+@)")
entries=[]
for name,filename,checksum,run,artifact,base,allowed in cases:
    hits=list((root/name).rglob(filename))
    assert len(hits)==1,(name,filename,len(hits))
    patch=hits[0]
    checksum_file=patch.parent/checksum
    assert not patch.is_symlink() and checksum_file.is_file()
    data=patch.read_bytes()
    assert 0<len(data)<10_000_000
    digest=hashlib.sha256(data).hexdigest()
    assert checksum_file.read_text().split()[0]==digest,(name,"checksum")
    content=data.decode("utf-8")
    assert not secret.search(content),(name,"credential-shaped literal")
    actual=set()
    for line in content.splitlines():
        if line.startswith("diff --git "):
            m=re.fullmatch(r"diff --git a/([^ ]+) b/([^ ]+)",line)
            assert m and m[1]==m[2],(name,"unexpected path")
            actual.add(m[1])
    assert actual==allowed,(name,sorted(actual),sorted(allowed))
    (out/filename).write_bytes(data)
    entries.append({"product":name,"file":filename,"sha256":digest,"bytes":len(data),"base_revision":base,"run":run,"artifact":artifact,"changed_paths":sorted(actual)})
(out/"index.json").write_text(json.dumps({"scope":"Qualified isolated release patch evidence only, not live source or deployment authorization. VELYQUA and Living Worlds patches are relative to held product PR revisions, not main.","entries":entries},indent=2)+"\n")
print("CONSOLIDATED_RELEASE_EVIDENCE",json.dumps(entries),flush=True)
