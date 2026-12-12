import gzip
import unittest
from repository_minimization import gzip_candidate, digest, REVISIONS


class RepositoryMinimizationTests(unittest.TestCase):
    def test_round_trip_and_repeatability(self):
        data = b'{"evidence":true}\n' * 1000
        encoded = gzip_candidate(data)
        self.assertEqual(gzip.decompress(encoded), data)
        self.assertEqual(encoded, gzip_candidate(data))
        self.assertLess(len(encoded), len(data))
        self.assertEqual(digest(gzip.decompress(encoded)), digest(data))

    def test_exact_scope(self):
        self.assertEqual(len(REVISIONS), 10)
        self.assertTrue(all(len(v) == 40 for v in REVISIONS.values()))
