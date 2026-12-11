"""Read-only public estate Python measurement; no repository code is executed.

GitHub Linguist bytes are an unpinned API observation. The independent tree
measurement uses exact Git commits and explicit, reviewable path rules.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from urllib.request import Request, urlopen

OWNER = "AndrewLamSingapore"
EXPECTED = {
    "AndrewLamSingapore", "authority-engine", "orqevia", "velyqua",
    "velyqua-website", "the-portal", "living-worlds", "sky-tablet",
    "maxwell-operations-toolkit", "lam-flask-portfolio",
}
LANG = {
    ".py":"Python", ".pyw":"Python", ".pyi":"Python", ".js":"JavaScript",
    ".jsx":"JavaScript", ".mjs":"JavaScript", ".cjs":"JavaScript",
    ".ts":"TypeScript", ".tsx":"TypeScript", ".mts":"TypeScript", ".cts":"TypeScript",
    ".sql":"SQL", ".sh":"Shell", ".bash":"Shell", ".zsh":"Shell",
    ".ps1":"PowerShell", ".bat":"Batch", ".cmd":"Batch",
    ".go":"Go", ".rs":"Rust", ".java":"Java", ".kt":"Kotlin",
    ".c":"C", ".h":"C/C++ header", ".cpp":"C++", ".cc":"C++", ".hpp":"C++",
    ".cs":"C#", ".rb":"Ruby", ".php":"PHP", ".swift":"Swift", ".lua":"Lua",
    ".r":"R", ".jl":"Julia", ".scala":"Scala", ".dart":"Dart",
    ".vue":"Vue", ".svelte":"Svelte", ".sol":"Solidity", ".pl":"Perl",
    ".ex":"Elixir", ".exs":"Elixir", ".fs":"F#", ".fsx":"F#",
}
# Every recognized source byte is included in the all-source measure.
# Only explicit path categories are separated; no attributes or content heuristics.
NON_CORE = {"test","tests","__tests__","spec","specs","fixtures","testdata",
            "vendor","vendored","third_party","node_modules","generated",
            "dist","build","coverage","examples","example","experiments",
            "benchmarks","docs","research","prototype","prototypes"}
SUPPORT = {"scripts","tools","tooling",".github"}
SHA = re.compile(r"^[a-f0-9]{40}$")


def api(path):
    request = Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "estate-python-audit",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def inventory():
    results = []
    for page in range(1, 11):
        batch = api(f"/users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("Invalid repository inventory")
        results.extend(batch)
        if len(batch) < 100:
            return results
    raise ValueError("Inventory pagination limit reached")


def categorize(path):
    parts = PurePosixPath(path).parts
    name = parts[-1].lower()
    dirs = {part.lower() for part in parts[:-1]}
    if dirs & NON_CORE or re.search(r"(^test_|^conftest\.py$|[._-](test|spec)\.|_test\.py$|_test\.go$|\.min\.js$)", name):
        return "non_core"
    if dirs & SUPPORT:
        return "support"
    return "core"


def measure_tree(raw):
    counts = {key: Counter() for key in ("all","core","support","non_core")}
    unknown = Counter()
    skipped = Counter()
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, filename = record.split(b"\t", 1)
        mode, kind, _, size = metadata.decode("ascii").split()
        if kind != "blob" or mode == "120000":
            skipped[kind if kind != "blob" else "symlink"] += 1
            continue
        path = filename.decode("utf-8", errors="surrogateescape")
        suffix = PurePosixPath(path).suffix.lower()
        language = LANG.get(suffix)
        if language is None:
            unknown[suffix or "(none)"] += int(size)
            continue
        counts["all"][language] += int(size)
        counts[categorize(path)][language] += int(size)
    return {
        "bytes": {key: dict(sorted(value.items())) for key,value in counts.items()},
        "unclassified_bytes_by_extension": dict(sorted(unknown.items())),
        "skipped_nonregular_entries": dict(skipped),
    }


def git_tree(name, commit):
    if name not in EXPECTED or not SHA.fullmatch(commit):
        raise ValueError("Unexpected repo or commit")
    with tempfile.TemporaryDirectory() as tmp:
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="", SSH_ASKPASS="",
                   GIT_ALLOW_PROTOCOL="https")
        def git(*args):
            return subprocess.run(["git", "-C", tmp, "-c", "credential.helper=",
                                  "-c", "core.hooksPath=" + os.devnull,
                                  "-c", "http.followRedirects=false", *args], check=True,
                                  env=env, capture_output=True, timeout=180).stdout
        git("init","--quiet")
        git("-c","protocol.file.allow=never","fetch","--quiet","--depth=1",
            "--no-tags","--no-recurse-submodules",
            f"https://github.com/{OWNER}/{name}.git", commit)
        if git("rev-parse","FETCH_HEAD").decode().strip() != commit:
            raise ValueError("Exact commit verification failed")
        return git("ls-tree","-r","-l","-z",commit)


def share(counts):
    total = sum(counts.values())
    return counts.get("Python",0) / total if total else None


def largest(counts):
    py = counts.get("Python",0)
    return py > 0 and all(py > value for key,value in counts.items() if key != "Python")


def report():
    repos = inventory()
    active = {item["name"]:item for item in repos if not item["archived"]}
    if set(active) != EXPECTED or any(item["private"] for item in active.values()):
        raise ValueError("Public active repository inventory changed; reconcile scope")
    rows = []
    for name,item in sorted(active.items()):
        from urllib.parse import quote
        branch = quote(item["default_branch"], safe="")
        base = f"/repos/{OWNER}/{name}"
        commit = api(f"{base}/commits/{branch}")["sha"]
        languages = api(f"{base}/languages")
        measured = measure_tree(git_tree(name,commit))
        final_commit = api(f"{base}/commits/{branch}")["sha"]
        if final_commit != commit:
            raise ValueError(f"{name}: default branch moved during measurement")
        all_source = measured["bytes"]["all"]
        core = measured["bytes"]["core"]
        rows.append({
            "repository": name, "commit": commit, "default_branch": item["default_branch"],
            "github_language_bytes_unpinned": languages,
            **measured, "python_all_share": share(all_source), "python_core_share": share(core),
            "github_python_largest": largest(languages),
            "tree_python_majority": share(all_source) is not None and share(all_source) > .5,
            "core_python_majority": share(core) is not None and share(core) > .5,
            "runtime_ownership_verified": False,
        })
    return {"schema":1,"owner":OWNER,"repositories":rows,
            "measurement_pass_count":sum(r["github_python_largest"] and
                r["tree_python_majority"] and r["core_python_majority"] for r in rows),
            "runtime_certification_count":0,
            "limitations":["Linguist result is an API snapshot, not pinned to Git tree SHA.",
                "Tree metric is a suffix/path-based proxy; unknown extensions are reported.",
                "Runtime ownership and frontend exceptions require manual evidence."]}


def markdown(data):
    lines = ["# Python estate measurement", "",
             "| Repository | Commit | GitHub Python largest | All source Python | Core Python |",
             "|---|---|---|---:|---:|"]
    def pct(x):
        return "N/A" if x is None else f"{x:.1%}"
    for r in data["repositories"]:
        lines.append(f'| {r["repository"]} | {r["commit"][:12]} | {r["github_python_largest"]} | {pct(r["python_all_share"])} | {pct(r["python_core_share"])} |')
    lines.extend(["",f'Measurement passes: {data["measurement_pass_count"]}/{len(data["repositories"])}',
                  "Runtime certifications: 0 (not assessed by this tool).","", *data["limitations"]])
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    data = report()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/"python-estate.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    md = markdown(data)
    (args.output/"python-estate.md").write_text(md,encoding="utf-8")
    print(md)
    return int(args.strict and data["measurement_pass_count"] != len(data["repositories"]))


if __name__ == "__main__":
    raise SystemExit(main())
