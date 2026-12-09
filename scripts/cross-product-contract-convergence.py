"""Cross-check canonical manifests and actual copied validators without external services."""
import hashlib,json,sys
from pathlib import Path
canonical=Path("canonical/portfolio-contracts")
root=Path("candidate")
name=sys.argv[1]
manifest=json.loads((canonical/"manifest.json").read_text())
assert json.loads((root/"contracts/portfolio-contracts.manifest.json").read_text())==manifest
mapping={
 "authority-engine":{"api/generated/portfolio-contracts.js":"generated/javascript/validators.js"},
 "the-portal":{"src/lib/generated/portfolio-contracts.js":"generated/javascript/validators.js"},
 "living-worlds":{"server/services/generated/portfolio-contracts.js":"generated/javascript/validators.js"},
 "velyqua":{"api/generated/portfolio-contracts.cjs":"generated/javascript/validators.cjs","src/contracts/portfolioContracts.ts":"generated/typescript/validators.ts"},
 "orqevia":{"app/generated/portfolio_contracts.py":"generated/python/portfolio_contracts.py"},
}
for filename,expected in manifest["schemas"].items():
    local=(root/"contracts"/filename).read_bytes()
    origin=(canonical/"schemas"/filename).read_bytes()
    assert json.loads(local)==json.loads(origin),(name,filename)
    normalized=(json.dumps(json.loads(local),indent=2,ensure_ascii=False)+"\n").encode()
    assert hashlib.sha256(normalized).hexdigest()==expected,(name,filename)
for path,origin in mapping[name].items():
    data=(root/path).read_bytes().replace(b"\r\n",b"\n")
    assert data==(canonical/origin).read_bytes().replace(b"\r\n",b"\n"),(name,path)
    assert hashlib.sha256(data).hexdigest()==manifest["generated"][origin]
print("CONTRACT_PARITY",name,manifest["contract_version"],len(manifest["schemas"]),len(mapping[name]),flush=True)
