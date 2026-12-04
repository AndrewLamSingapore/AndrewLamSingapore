"""Create/verify portable Git bundles of exact reviewed public revisions.

Run in an owner-controlled disposable directory. Does not install dependencies,
copy working-tree data, credentials, or deploy anything. Fetch requires network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

OWNER = "AndrewLamSingapore"
REPOS = frozenset(("authority-engine", "maxwell-operations-toolkit", "orqevia", "the-portal", "velyqua", "living-worlds", "sky-tablet", "velyqua-website", "lam-flask-portfolio", "AndrewLamSingapore"))


def run(*args: str, cwd: Path) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, stderr=subprocess.STDOUT).strip()


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_revisions(revisions):
    if not isinstance(revisions, dict) or set(revisions) != REPOS:
        raise ValueError("Exactly ten known repository revisions required")
    if any(not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha) for sha in revisions.values()):
        raise ValueError("Full lowercase Git commit IDs required")
    return revisions


def create(output: Path, revisions: dict) -> None:
    validate_revisions(revisions)
    # Refuse to overwrite existing backup material.
    output.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for name, sha in sorted(revisions.items()):
        with tempfile.TemporaryDirectory(prefix="source-vault-") as folder:
            repo = Path(folder)
            run("init", "--bare", cwd=repo)
            # Full ancestry for an independently restorable bundle.
            run("-c", "credential.helper=", "fetch", "--no-tags", f"https://github.com/{OWNER}/{name}.git", sha, cwd=repo)
            if run("rev-parse", "FETCH_HEAD", cwd=repo) != sha:
                raise ValueError("Source revision mismatch")
            run("update-ref", "refs/heads/snapshot", sha, cwd=repo)
            path = output / (name + ".bundle")
            run("bundle", "create", str(path.resolve()), "refs/heads/snapshot", cwd=repo)
            manifest[name] = {"revision": sha, "sha256": digest(path), "bytes": path.stat().st_size}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    verify(output)


def verify(folder: Path) -> None:
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    validate_revisions({name: entry["revision"] for name, entry in manifest.items()})
    for name, entry in sorted(manifest.items()):
        path = folder / (name + ".bundle")
        if path.is_symlink() or path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
            raise ValueError(f"Bundle integrity mismatch: {name}")
        with tempfile.TemporaryDirectory(prefix="source-restore-") as tmp:
            repo = Path(tmp)
            run("init", "--bare", cwd=repo)
            run("bundle", "verify", str(path.resolve()), cwd=repo)
            run("fetch", str(path.resolve()), "refs/heads/snapshot:refs/heads/restored", cwd=repo)
            if run("rev-parse", "refs/heads/restored", cwd=repo) != entry["revision"]:
                raise ValueError(f"Restored revision mismatch: {name}")
            run("fsck", "--full", cwd=repo)
    print("Verified ten Git bundles and independently restored commit identities. No dependencies or production data verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("create", "verify"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--revisions", type=Path)
    args = parser.parse_args()
    if args.mode == "create":
        if args.revisions is None:
            parser.error("create requires --revisions")
        create(args.folder, json.loads(args.revisions.read_text(encoding="utf-8")))
    else:
        verify(args.folder)
