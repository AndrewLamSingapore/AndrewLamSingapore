import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("vault", Path(__file__).resolve().with_name("source-vault.py"))
vault = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vault)


class VaultTest(unittest.TestCase):
    def test_local_bundle_restore_and_corruption_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            vault.run("init", cwd=source)
            (source / "fixture.txt").write_text("synthetic evidence", encoding="utf-8")
            vault.run("add", "fixture.txt", cwd=source)
            vault.run("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "Fixture", cwd=source)
            sha = vault.run("rev-parse", "HEAD", cwd=source)
            vault.run("update-ref", "refs/heads/snapshot", sha, cwd=source)
            manifest = {}
            for name in vault.REPOS:
                path = root / (name + ".bundle")
                vault.run("bundle", "create", str(path), "refs/heads/snapshot", cwd=source)
                manifest[name] = {"revision": sha, "sha256": vault.digest(path), "bytes": path.stat().st_size}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            expected = {name: sha for name in vault.REPOS}
            vault.verify(root, expected)
            wrong = dict(expected, orqevia="a" * 40)
            with self.assertRaisesRegex(ValueError, "independently supplied"):
                vault.restore(root, root / "wrong", wrong)
            self.assertFalse((root / "wrong").exists())
            restored = root / "restored"
            vault.restore(root, restored, expected)
            self.assertEqual(json.loads((restored / "RESTORED.json").read_text())["revisions"], expected)
            for name in vault.REPOS:
                repo = restored / (name + ".git")
                self.assertEqual(vault.run("rev-parse", "HEAD", cwd=repo), sha)
                self.assertEqual(vault.run("show", "HEAD:fixture.txt", cwd=repo), "synthetic evidence")
                self.assertEqual(vault.run("remote", cwd=repo), "")
            with self.assertRaises(FileExistsError):
                vault.restore(root, restored, expected)
            path = root / "orqevia.bundle"
            with path.open("ab") as stream:
                stream.write(b"corrupt")
            with self.assertRaisesRegex(ValueError, "integrity mismatch"):
                vault.verify(root)
            with self.assertRaisesRegex(ValueError, "integrity mismatch"):
                vault.restore(root, root / "corrupted", expected)
            self.assertFalse((root / "corrupted").exists())

    def test_invalid_revisions_rejected(self):
        with self.assertRaises(ValueError):
            vault.validate_revisions({"../escape": "a" * 40})
        with self.assertRaises(ValueError):
            vault.validate_revisions({name: "main" for name in vault.REPOS})


if __name__ == "__main__":
    unittest.main()
