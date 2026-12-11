import unittest
import os
from unittest.mock import patch
from python_estate_audit import git_tree, categorize, measure_tree, share, largest, markdown

def entry(path, size, mode="100644", kind="blob"):
    return f"{mode} {kind} {'a'*40} {size}\t{path}\0".encode()

class EstateAuditTests(unittest.TestCase):
    def test_all_includes_support_tests_generated(self):
        r=measure_tree(entry("app/core.py",50)+entry("tests/test_x.py",100)
            +entry("src/ui.tsx",80)+entry("scripts/build.py",20)
            +entry("src/generated/a.js",10)+entry("notes.md",900))
        self.assertEqual(r["bytes"]["all"],{"JavaScript":10,"Python":170,"TypeScript":80})
        self.assertEqual(r["bytes"]["core"],{"Python":50,"TypeScript":80})
        self.assertEqual(r["bytes"]["support"],{"Python":20})
        self.assertEqual(r["bytes"]["non_core"],{"JavaScript":10,"Python":100})
        self.assertEqual(r["unclassified_bytes_by_extension"],{".md":900})
        self.assertGreater(share(r["bytes"]["all"]),.5)
        self.assertLess(share(r["bytes"]["core"]),.5)

    def test_zero_tie_and_strict_largest(self):
        self.assertIsNone(share({}))
        self.assertFalse(largest({}))
        self.assertFalse(largest({"Python":10,"JavaScript":10}))
        self.assertTrue(largest({"Python":10,"JavaScript":9}))

    def test_paths_and_nonregular_entries(self):
        self.assertEqual(categorize("src/component.test.tsx"),"non_core")
        self.assertEqual(categorize("src/test_engine.py"),"non_core")
        self.assertEqual(categorize("src/contest.js"),"core")
        r=measure_tree(entry("link.py",10,"120000")+entry("module", "-", "160000","commit"))
        self.assertEqual(r["bytes"]["all"],{})
        self.assertEqual(r["skipped_nonregular_entries"],{"symlink":1,"commit":1})

    def test_git_does_not_inherit_configuration_or_credentials(self):
        with patch.dict(os.environ, {"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"credential.helper",
                                     "GIT_CONFIG_VALUE_0":"unsafe","GIT_DIR":"/unexpected"}):
            with patch("python_estate_audit.subprocess.run") as run:
                run.side_effect = [type("Result",(),{"stdout":value})()
                                   for value in (b"",b"",b"a"*40+b"\n",b"")]
                self.assertEqual(git_tree("orqevia","a"*40),b"")
                for call in run.call_args_list:
                    command = call.args[0]
                    env = call.kwargs["env"]
                    self.assertNotIn("GIT_CONFIG_COUNT",env)
                    self.assertNotIn("GIT_DIR",env)
                    self.assertEqual(env["GIT_ALLOW_PROTOCOL"],"https")
                    self.assertEqual(env["GIT_CONFIG_GLOBAL"],os.devnull)
                    self.assertIn("credential.helper=",command)
                    self.assertIn("http.followRedirects=false",command)

    def test_markdown_never_claims_runtime_certification(self):
        self.assertIn("Runtime certifications: 0",markdown({"repositories":[],"measurement_pass_count":0,"limitations":[]}))

if __name__ == "__main__":
    unittest.main()
