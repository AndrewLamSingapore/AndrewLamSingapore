import unittest

from lam_core import require_nonblank, require_positive_finite


class ValidationTests(unittest.TestCase):
    def test_text_preserved(self):
        self.assertEqual(require_nonblank("  水  "), "  水  ")

    def test_invalid_text(self):
        for value in ("", " \t\n", None, 1, b"x"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "name"):
                require_nonblank(value, field="name")

    def test_positive_numbers_preserved(self):
        for value in (1, 1.5, 1e-300, 10**200):
            with self.subTest(value=value):
                self.assertIs(require_positive_finite(value), value)

    def test_invalid_numbers(self):
        for value in (True, False, 0, -1, -0.0, float("nan"), float("inf"),
                      -float("inf"), "1", None, 10**400):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "height"):
                require_positive_finite(value, field="height")


if __name__ == "__main__":
    unittest.main()
