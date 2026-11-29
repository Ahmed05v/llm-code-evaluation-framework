import csv
import json
from pathlib import Path
import tempfile
import unittest

from evaluate import evaluate, write_reports


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.report = evaluate()
        self.rows = self.report["results"]

    def test_references_pass_every_case(self):
        reference = [row for row in self.rows if row["candidate"] == "reference"]
        self.assertEqual(len(reference), 8)
        self.assertEqual({row["status"] for row in reference}, {"pass"})

    def test_touching_interval_regression(self):
        wrong = [row for row in self.rows if row["status"] == "wrong_answer"]
        self.assertEqual(len(wrong), 1)
        self.assertEqual(wrong[0]["case"], "touching")
        self.assertEqual(wrong[0]["expected"], [[1, 4]])
        self.assertEqual(wrong[0]["actual"], [[1, 3], [3, 4]])

    def test_syntax_failure_is_recorded_at_candidate_level(self):
        syntax = [row for row in self.rows if row["status"] == "syntax_error"]
        self.assertEqual(len(syntax), 1)
        self.assertIsNone(syntax[0]["case"])

    def test_runtime_error_carries_exception_type(self):
        runtime = [row for row in self.rows if row["status"] == "runtime_error"]
        self.assertEqual([(row["case"], row["detail"]) for row in runtime], [("empty", "IndexError")])

    def test_reports_are_deterministic_and_consistent(self):
        with tempfile.TemporaryDirectory() as path:
            directory = Path(path)
            write_reports(self.report, directory)
            self.assertEqual(json.loads((directory / "results.json").read_text(encoding="utf-8")), evaluate())
            with (directory / "results.csv").open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), len(self.rows))
            self.assertEqual(self.report["summary"], {"pass": 14, "runtime_error": 1, "syntax_error": 1, "wrong_answer": 1})
