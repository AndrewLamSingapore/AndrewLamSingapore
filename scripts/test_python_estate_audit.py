import unittest
from python_estate_audit import categorize, measure_tree, share, largest, markdown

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

    def test_markdown_never_claims_runtime_certification(self):
        self.assertIn("Runtime certifications: 0",markdown({"repositories":[],"measurement_pass_count":0,"limitations":[]}))

if __name__ == "__main__":
    unittest.main()
