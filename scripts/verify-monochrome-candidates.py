"""Verify archived monochrome candidates in disposable public-source Git checkouts.

No product code execution, dependency installs, credentials, deployments or writes.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs/qualification/monochrome/20261211"
OWNER = "AndrewLamSingapore"
CANDIDATES = {
    "orqevia": ("efba570137afadf5338a3a1e3bb6fb7629d0ba19", "orqevia-shared-light-tokens.patch", ["clients/shared/tokens.css", "clients/pwa/style.css", "clients/public/assets/site.css"]),
    "velyqua": ("cde5deb5177dca40784e3c69d48b3cce8c930015", "velyqua-palette.patch", ["src/brand/tokens.ts"]),
    "velyqua-website": ("d9eb7f0e42f690d43c84b9e74866f9704db40656", "velyqua-website-palette.patch", ["design/tokens.json", "tailwind.config.ts", "app/globals.css"]),
    "authority-engine": ("6d8a646971dc7aa7a4b37895a49b1125a20916e2", "authority-engine-v2-palette.patch", ["src/v2/v2.css", "tests/v2-design-contract.test.mjs"]),
    "the-portal": ("ddfeb37b92b604df0d42c8bdb0d8b5a3ea8405b8", "the-portal-palette.patch", ["styles.css"]),
    "living-worlds": ("cedc750b9ff199bbd6a6675cdc4329b5b5d6be62", "living-worlds-palette.patch", ["public-refresh.css"]),
    "sky-tablet": ("eded3e39783fc83516d88bacb1449a01eab3d042", "sky-tablet-palette.patch", ["authority-family.css"]),
    "maxwell-operations-toolkit": ("934c42950b472ede0423a5302f7f3076a202e0b6", "maxwell-operations-toolkit-palette.patch", ["public/workload.html", "public/workload-zh.html"]),
    "lam-flask-portfolio": ("96c90dec0f6e7c1d7d1906407b2081c4035a9be5", "lam-flask-portfolio-palette.patch", ["static/css/styles.css", "templates/base.html"]),
}

def git(cwd, *args):
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.autocrlf=false", *args],
        cwd=cwd, check=True, capture_output=True, text=True, timeout=150,
    )
    return result.stdout.strip()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(repo, base, name, expected, work):
    patch = ARCHIVE / name
    data = patch.read_bytes()
    if len(data) > 500_000:
        raise ValueError("Oversized patch")
    headers = re.findall(rb"^diff --git a/([^\r\n ]+) b/([^\r\n ]+)$", data, re.M)
    paths = [a.decode("ascii") for a, b in headers if a == b]
    if len(headers) != len(paths) or sorted(paths) != sorted(expected):
        raise ValueError("Patch header allowlist mismatch")
    if re.search(rb"^(?:new file mode|deleted file mode|old mode|new mode|rename from|rename to|GIT binary patch)\b", data, re.M):
        raise ValueError("Unexpected file operation")
    git(work, "init", "-q")
    git(work, "remote", "add", "origin", f"https://github.com/{OWNER}/{repo}.git")
    git(work, "fetch", "--no-tags", "--depth=1", "origin", base)
    git(work, "checkout", "--detach", "--quiet", "FETCH_HEAD")
    if git(work, "rev-parse", "HEAD") != base or git(work, "status", "--porcelain"):
        raise ValueError("Base checkout mismatch")
    for p in expected:
        if not (work / p).is_file() or (work / p).is_symlink():
            raise ValueError("Non-regular allowed path")
    before = {p: digest(work / p) for p in expected}
    git(work, "apply", "--check", "--index", str(patch))
    git(work, "apply", "--index", str(patch))
    actual = git(work, "diff", "--cached", "--name-only").splitlines()
    if sorted(actual) != sorted(expected):
        raise ValueError(f"Changed path mismatch: {actual}")
    after = {p: digest(work / p) for p in expected}
    if any(before[p] == after[p] for p in expected):
        raise ValueError("Expected changed file was unchanged")
    git(work, "apply", "--reverse", "--check", "--index", str(patch))
    git(work, "apply", "--reverse", "--index", str(patch))
    if git(work, "status", "--porcelain") or before != {p: digest(work / p) for p in expected}:
        raise ValueError("Reverse application failed to restore pinned tree")
    return {"repository": repo, "base": base, "patch_sha256": hashlib.sha256(data).hexdigest(), "files": expected, "before": before, "after": after, "git_apply_and_reverse": "pass"}

def main():
    results = []
    failures = []
    for repo, (base, name, expected) in CANDIDATES.items():
        with tempfile.TemporaryDirectory(prefix="monochrome-") as work:
            try:
                result = verify(repo, base, name, expected, Path(work))
                results.append(result)
                print(json.dumps(result), flush=True)
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                failure = {"repository": repo, "error": str(exc), "stderr": getattr(exc, "stderr", None)}
                failures.append(failure)
                print(json.dumps(failure), flush=True)
    report = {"scope": "Git apply and exact reversal only; not browser, product tests, or production acceptance", "passed": results, "failed": failures}
    (ROOT / "monochrome-replay-result.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"MONOCHROME_REPLAY {len(results)}/{len(CANDIDATES)} repositories", flush=True)
    if failures or len(results) != len(CANDIDATES):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
