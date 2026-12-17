"""Read-only integrity verification of permanently archived historical evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path("docs/qualification/candidates/20261209")
EXPECTED = (
    ("orqevia/integrated.patch", "b4faa705877f0ef646185595b3f53db6ac8a3683d4f3865dfe42f538d5a3c7b9", 48215576827, 16241119864),
    ("the-portal/rendering.patch", "27f50cd0add8098cddbdb66073a2ddeb14d4632f58af6fcca102405e869035b7", 48214079815, 16242077176),
    ("the-portal/living-rendering.patch", "b232960bbe6c53b72389291c932a4f8d2d5410ab77cfeb36587db0bbaa2406b1", 48214851678, 16241309429),
    ("studio-experimental/package.json.txt", "9f9e071ed96d1977ac6be11926a122b5e2cba534ce9eb6e3761bf26cc22acd9f", 48208929491, 16240815570),
    ("studio-experimental/package-lock.json.txt", "1aee972087b5d69bedc8a79e04c1b06b1c57224adac2a59993cb404f0ed5c1ed", 48208929491, 16240815570),
    ("velyqua/package.json.txt", "fce8e6c10dc78cb019803c20491c93a15df3a9042e1162f5613f3b4dc06b6416", 48208929491, 16240815570),
    ("velyqua/package-lock.json.txt", "8cd4c098960f8926a9a43a0cdeb34c02eaae9492298f19cada419a003846d7bd", 48208929491, 16240815570),
    ("release/velyqua-combined.patch", "cfc8bf4ffa7897f78813e7bd8d9c36f10b44d53aeda41758a46c2df3ed895093", 48218571520, 16244541781),
    ("release/portal-combined.patch", "b3466b4c6b3b91511c59730e1ffe4e96220c9c3466cfc8c59ae0cc3a29aa17ea", 48218985783, 16244586944),
    ("release/studio-combined.patch", "10677a91b21ad66e240926f5fcffd6c16f5b489318c74a5ad26584e8e1cd40dd", 48235866099, 16251613086),
    ("release/living-homepage.patch", "614c886602141e94ab170f9198dd99a3e6afef6bc90084fb0f03b6ed3ae03476", 48235789158, 16252408546),
    ("the-portal/portal-final-rendering.patch", "c8fb122cb0a5296fe592be7f15587c2d5fb2ba362c0bb59863209804566bfb1d", 48237646244, 16252546716),
    ("the-portal/candidate-tree.txt", "46a1d7a8f5bb15092ee61dae4e7128e19ca9e01832212cdacb00b7006ec75e00", 48237646244, 16252546716),
)

def verify():
    entries = []
    allowed = {"index.json", *(row[0] for row in EXPECTED)}
    actual = set()
    for item in ROOT.rglob("*"):
        if item.is_symlink():
            raise ValueError(f"Symlink in evidence: {item}")
        if item.is_file():
            actual.add(item.relative_to(ROOT).as_posix())
    if actual != allowed:
        raise ValueError(f"Unexpected evidence inventory: {actual ^ allowed}")
    for name, expected, run, artifact in EXPECTED:
        data = (ROOT / name).read_bytes()
        data.decode("utf-8")
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Evidence hash mismatch: {name}")
        entries.append({"path": name, "sha256": expected, "bytes": len(data),
                        "run": run, "artifact": artifact,
                        "checksum_basis": "recovered bytes" if name in (
                            "the-portal/rendering.patch", "the-portal/living-rendering.patch",
                            "the-portal/candidate-tree.txt"
                        ) else "original qualification checksum"})
    index = (json.dumps({
        "scope": "Historical isolated qualification evidence only; not deployed source or release authorization.",
        "entries": entries,
    }, indent=2) + "\n").encode("utf-8")
    if (ROOT / "index.json").read_bytes() != index:
        raise ValueError("Evidence index mismatch")
    print(f"Verified {len(entries)} selected evidence files")

if __name__ == "__main__":
    verify()
