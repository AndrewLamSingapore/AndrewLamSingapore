"""Measure pinned public trees and prepare reversible, non-deploying size candidates."""
import argparse
import gzip
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path
import tempfile

REVISIONS = {
    "authority-engine": "bd7ad5d6797b483d29853591d5f3f0f1cfadbb0a",
    "AndrewLamSingapore": "845ee369a8950a8fe59cde8596044f0c6c7aeed5",
    "velyqua": "aa337b644878d489cca5a1fea99a403a1c8088b3",
    "the-portal": "6b79ad91d72e4b7d7f0413a647497bc4f6b43569",
    "orqevia": "85a182142f74a86c13d75d99f7971e3799c7d55a",
    "living-worlds": "06023b152a5ce30c4e0230c4baa4fc324296efe8",
    "sky-tablet": "c9c01e717d8ad6810af122ede1c220225be73436",
    "velyqua-website": "38824cd2599eed7969aeabcd27a01e0a7a9da65e",
    "maxwell-operations-toolkit": "95ee56031c6f08e59a8aaaf262189d5af18987a7",
    "lam-flask-portfolio": "5d84cda1da6f83361da23bf247d66e4644d426b8",
}
ARCHIVES = {
    "orqevia": (
        "docs/deployments/20261015-total-integration/TOTAL-RECONCILIATION-REGISTER.json",
        "docs/evidence/autonomy-20261013/SWEEP-20261013T012324Z.json",
        "docs/evidence/activity-pocket-source-inventory.json",
    ),
}
IMAGES = {
    "authority-engine": ("public/brands/orqevia/generated-original.png",),
    "the-portal": ("assets/brands/orqevia/generated-original.png",),
    "velyqua": ("docs/ads/ad-1600x900.png",),
    "living-worlds": ("docs/ads/ad-1600x900.png",),
    "sky-tablet": ("docs/ads/ad-1600x900.png",),
    "velyqua-website": ("public/og.png",),
}
VIDEOS = {
    "authority-engine": (
        "public/cinematic-assets/living-frontier-20261210/film.mp4",
        "public/cinematic-assets/living-frontier-20261210/film-480p.mp4",
    ),
    "living-worlds": (
        "assets/previews/live-capture-v2-20261024-45a79efc/game-trailer-60s-v2.mp4",
        "assets/previews/live-capture-v2-20261024-45a79efc/game-technical-demo-30s-v2.mp4",
        "assets/previews/live-capture-v2-20261024-45a79efc/game-teaser-15s-v2.mp4",
    ),
    "sky-tablet": (
        "assets/previews/live-capture-v2-20261024-45a79efc/sky-trailer-60s-v2.mp4",
        "assets/previews/live-capture-v2-20261024-45a79efc/sky-technical-demo-30s-v2.mp4",
        "assets/previews/live-capture-v2-20261024-45a79efc/sky-teaser-15s-v2.mp4",
    ),
}


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, stderr=subprocess.PIPE, timeout=240)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def gzip_candidate(data):
    encoded = gzip.compress(data, compresslevel=9, mtime=0)
    if gzip.decompress(encoded) != data:
        raise ValueError("archive round-trip mismatch")
    return encoded


def inventory(root, revision):
    raw = run("git", "ls-tree", "-r", "-l", "-z", revision, cwd=root)
    files = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        mode, kind, sha, size = meta.split()
        if kind == b"blob":
            files.append({"path": path.decode("utf-8"), "sha": sha.decode(), "bytes": int(size)})
    return files


def probe(path):
    return json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)))


def pixel_digest(path):
    return digest(run("ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"))


def candidate(root, name, relative, kind, out):
    original = root / relative
    raw = original.read_bytes()
    target = out / "candidates" / name / relative
    target = target.with_suffix(target.suffix + {"gzip": ".gz", "image": ".webp", "video": ".optimized.mp4"}[kind])
    target.parent.mkdir(parents=True, exist_ok=True)
    row = {"repository": name, "revision": REVISIONS[name], "source": relative,
           "original_bytes": len(raw), "original_sha256": digest(raw), "kind": kind}
    try:
        if kind == "gzip":
            target.write_bytes(gzip_candidate(raw))
            row["verification"] = "byte-identical decompression; reference migration still required"
        elif kind == "image":
            run("ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(original),
                "-frames:v", "1", "-c:v", "libwebp", "-lossless", "1", "-compression_level", "6", str(target))
            before, after = probe(original)["streams"][0], probe(target)["streams"][0]
            if (before["width"], before["height"]) != (after["width"], after["height"]) or pixel_digest(original) != pixel_digest(target):
                raise ValueError("decoded RGBA mismatch")
            row["verification"] = "decoded RGBA and dimensions identical; browser/SEO/branding review required"
        else:
            run("ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(original),
                "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-preset", "fast",
                "-crf", "26", "-c:a", "copy", "-movflags", "+faststart", str(target))
            before, after = probe(original), probe(target)
            av = [s for s in before["streams"] if s["codec_type"] == "video"][0]
            bv = [s for s in after["streams"] if s["codec_type"] == "video"][0]
            if (av["width"], av["height"]) != (bv["width"], bv["height"]):
                raise ValueError("video dimensions changed")
            if abs(float(before["format"]["duration"]) - float(after["format"]["duration"])) > 0.1:
                raise ValueError("video duration changed")
            if [s["codec_name"] for s in before["streams"] if s["codec_type"] == "audio"] != [s["codec_name"] for s in after["streams"] if s["codec_type"] == "audio"]:
                raise ValueError("audio stream codec/count changed")
            row["verification"] = "dimensions, duration and audio codec/count checked; lossy candidate requires visual/audio and browser review"
        encoded = target.read_bytes()
        row.update(candidate_bytes=len(encoded), candidate_sha256=digest(encoded), savings=len(raw)-len(encoded))
        if len(encoded) >= len(raw):
            target.unlink()
            row["status"] = "NO_SAVINGS"
        else:
            row.update(status="REVIEW_REQUIRED", artifact=target.relative_to(out).as_posix())
    except (OSError, ValueError, subprocess.SubprocessError, KeyError, IndexError) as exc:
        target.unlink(missing_ok=True)
        row.update(status="BLOCKED", reason=type(exc).__name__)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    report = {"scope": "pinned public tracked blobs; not Git history or deployment size",
              "production_modified": False, "repositories": [], "candidates": []}
    all_blobs = defaultdict(list)
    with tempfile.TemporaryDirectory() as temporary:
        for name, revision in REVISIONS.items():
            root = Path(temporary) / name
            root.mkdir()
            run("git", "init", "-q", cwd=root)
            run("git", "fetch", "--no-tags", "--depth=1", f"https://github.com/AndrewLamSingapore/{name}.git", revision, cwd=root)
            run("git", "checkout", "--detach", "--quiet", revision, cwd=root)
            if run("git", "rev-parse", "HEAD", cwd=root).decode().strip() != revision:
                raise ValueError("revision mismatch")
            files = inventory(root, revision)
            report["repositories"].append({"name": name, "revision": revision, "files": len(files),
                "tracked_bytes": sum(f["bytes"] for f in files),
                "largest": sorted(files, key=lambda f: f["bytes"], reverse=True)[:10]})
            for f in files:
                all_blobs[f["sha"]].append({"repository": name, **f})
            for kind, mapping in (("gzip", ARCHIVES), ("image", IMAGES), ("video", VIDEOS)):
                for relative in mapping.get(name, ()):
                    report["candidates"].append(candidate(root, name, relative, kind, out))
    report["duplicate_groups"] = sorted(
        (group for group in all_blobs.values() if len(group) > 1 and group[0]["bytes"] > 0),
        key=lambda g: (len(g)-1)*g[0]["bytes"], reverse=True)
    report["tracked_bytes"] = sum(r["tracked_bytes"] for r in report["repositories"])
    report["candidate_savings_bytes"] = sum(r["savings"] for r in report["candidates"] if r["status"] == "REVIEW_REQUIRED")
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Repository minimization candidates", "", "| Repository | Tracked bytes | Files |", "|---|---:|---:|"]
    lines += [f'| {r["name"]} | {r["tracked_bytes"]:,} | {r["files"]} |' for r in report["repositories"]]
    lines += ["", "| Candidate | Before | After | Status |", "|---|---:|---:|---|"]
    lines += [f'| {r["repository"]}/{r["source"]} | {r["original_bytes"]:,} | {r.get("candidate_bytes", 0):,} | {r["status"]} |' for r in report["candidates"]]
    lines += ["", f'Proposed savings: {report["candidate_savings_bytes"]:,} bytes. No source replacements or production changes.']
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if any(r["status"] == "BLOCKED" for r in report["candidates"]):
        raise SystemExit("One or more candidate checks blocked; see report")


if __name__ == "__main__":
    main()
