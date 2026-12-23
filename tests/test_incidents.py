import unittest
from pathlib import Path

from databridge.app import Application


class DataBridgeIncidentTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()

    def test_invalid_source_row_is_reported_not_silently_dropped(self):
        rows = ["A,10", "B,20x", "C,30"]
        result = self.app.runner.run("J17", "station-a", rows)
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual(result.imported, 2)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(result.errors[0].line_number, 2)
        self.assertIn("integer", result.errors[0].reason.lower())
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 40})

    def test_exact_duplicate_does_not_increase_summary(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        self.app.runner.run("J2", "station-a", ["A,10"])
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_conflicting_duplicate_is_reported_and_original_is_preserved(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        result = self.app.runner.run("J2", "station-a", ["A,11"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(len(result.errors), 1)
        self.assertIn("conflict", result.errors[0].reason.lower())
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_failed_job_can_be_retried_with_same_id(self):
        first = self.app.runner.run("J-retry", "station-a", ["A,10", "B,not-a-number"])
        self.assertEqual(first.status, "PARTIAL")
        second = self.app.runner.run("J-retry", "station-a", ["A,10", "B,20"])
        self.assertEqual(second.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 30})

    def test_completed_job_is_still_skipped(self):
        first = self.app.runner.run("J-done", "station-a", ["A,10"])
        second = self.app.runner.run("J-done", "station-a", ["B,20"])
        self.assertEqual(first.status, "SUCCESS")
        self.assertEqual(second.status, "SKIPPED")
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_actual_shift_file_reports_the_bad_second_row(self):
        lines = Path("data/shift.csv").read_text(encoding="utf-8").splitlines()
        result = self.app.runner.run("J17", "station-a", lines)
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual(result.imported, 2)
        self.assertEqual([(e.line_number, e.reason) for e in result.errors],
                         [(2, "value must be an integer")])
        self.assertEqual(self.app.analytics.summary("station-a"),
                         {"count": 2, "total": 40})

    def test_duplicate_inside_one_batch_is_idempotent(self):
        result = self.app.runner.run("J-batch", "station-a", ["A,10", "A,10"])
        self.assertEqual((result.status, result.imported), ("SUCCESS", 1))
        self.assertEqual(self.app.analytics.summary("station-a"),
                         {"count": 1, "total": 10})

    def test_blank_and_negative_rows_have_line_diagnostics(self):
        result = self.app.runner.run("J-invalid", "station-a", [",10", "B,-2"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual([error.line_number for error in result.errors], [1, 2])
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 0, "total": 0})


if __name__ == "__main__":
    unittest.main()
