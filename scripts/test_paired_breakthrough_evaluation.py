import copy
import unittest
from paired_breakthrough_evaluation import evaluate, unique_object


class PairedEvaluation(unittest.TestCase):
    def setUp(self):
        self.plan = dict(repository="orqevia", baseline_sha="a"*40,
                         candidate_sha="b"*40, metric="synthetic points",
                         direction="higher", min_cases=3, min_median_gain=2,
                         max_case_regression=0, case_ids=["a", "b", "c"])
        self.obs = {key: self.plan[key] for key in
                    ("repository", "baseline_sha", "candidate_sha", "metric")}
        self.obs["cases"] = [
            dict(id=case, baseline=5, candidate=8, guard_violation=False)
            for case in self.plan["case_ids"]]

    def test_improvement(self):
        result = evaluate(self.plan, self.obs)
        self.assertEqual(result["result"], "CANDIDATE_CRITERIA_MET")
        self.assertEqual(result["median_gain"], 3)

    def test_lower_is_better(self):
        self.plan["direction"] = "lower"
        for row in self.obs["cases"]:
            row["candidate"] = 2
        self.assertEqual(evaluate(self.plan, self.obs)["median_gain"], 3)

    def test_guard_failure_overrides_gain(self):
        self.obs["cases"][0]["guard_violation"] = True
        self.assertIn("reported_guard_violation", evaluate(self.plan, self.obs)["failures"])

    def test_regression_cannot_hide_in_median(self):
        self.obs["cases"][0]["candidate"] = 4
        self.assertIn("case_regression_above_limit", evaluate(self.plan, self.obs)["failures"])

    def test_no_gain(self):
        for row in self.obs["cases"]:
            row["candidate"] = 5
        self.assertIn("median_gain_below_target", evaluate(self.plan, self.obs)["failures"])

    def test_missing_duplicate_unplanned_invalid(self):
        for mutation in ("missing", "duplicate", "unplanned", "nan", "bool", "binding", "guard"):
            obs = copy.deepcopy(self.obs)
            if mutation == "missing":
                obs["cases"].pop()
            elif mutation == "duplicate":
                obs["cases"][1]["id"] = "a"
            elif mutation == "unplanned":
                obs["cases"][1]["id"] = "d"
            elif mutation == "nan":
                obs["cases"][0]["candidate"] = float("nan")
            elif mutation == "bool":
                obs["cases"][0]["candidate"] = True
            elif mutation == "binding":
                obs["candidate_sha"] = "c"*40
            else:
                obs["cases"][0]["guard_violation"] = 0
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                evaluate(self.plan, obs)

    def test_invalid_plan(self):
        for field, value in (("min_cases", True), ("min_median_gain", 0),
                             ("max_case_regression", -1), ("direction", "unknown"),
                             ("case_ids", ["a", "a", "b"]), ("repository", "unknown")):
            plan = dict(self.plan, **{field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                evaluate(plan, self.obs)

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            unique_object([("x", 1), ("x", 2)])


if __name__ == "__main__":
    unittest.main()
