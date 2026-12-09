"""Repin source identity only, never expected numerical results or verification logic."""
from pathlib import Path
import subprocess
pins=[["maxwell","50a07f7d538092b3af882f88ac42c870de801756","9c60b839cabdd2a704a27c5a850a8a4755affe43","demo_maxwell_receipt.py","verify_maxwell_receipt.mjs"],["velyqua","b676a77e46fb28f6af559175d2edd741ef6d9a08","d7c7303b6c5110b856abfb41aef367e8a19d2eef","demo_velyqua_receipt.mjs","verify_velyqua_receipt.py"],["portal","192be83268dc72d6f686e3570e3d400fc2df0ec8","b526b929da5aea01abf7ba9f2603d9f6c31f0fd8","demo_portal_receipt.mjs","verify_portal_receipt.py"],["living-worlds","aaf25c87c81ae0b135aa0afdf089f037e53bef7b","0167662cda79d0edf9b740a5eae31aef2e64f4aa","demo_living_worlds_receipt.mjs","verify_living_worlds_receipt.py"],["genesis","0282dd1166621aef59b505a3a533113fdebd0758","8762da2346e1b963704dc9c321ea1b9e521d8cb1","demo_genesis_receipt.py","verify_genesis_receipt.mjs"]]
def git(path,*args):
    return subprocess.check_output(["git","-C",path,*args],text=True).strip()
assert git("orqevia","rev-parse","HEAD")=="88ac6388a82a93efa8c4129098c3c1175bd27664"
assert not git("orqevia","status","--porcelain")
root=Path("orqevia/scripts")
ledger=root/"verify_cross_product_ledger.py"
for product,old,new,demo,verifier in pins:
    assert git(product,"rev-parse","HEAD")==new
    assert not git(product,"status","--porcelain")
    for path in (root/demo,root/verifier,ledger):
        s=path.read_text()
        assert s.count(old)==1,(str(path),old,s.count(old))
        path.write_text(s.replace(old,new))
    print("INTEROP_PIN",product,new)
assert len(git("orqevia","diff","--name-only").splitlines())==11
subprocess.run(["git","-C","orqevia","diff","--check"],check=True)
