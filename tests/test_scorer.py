import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vita_benchmark.scorer import score_rows, validate_submission_rows


class ScorerTest(unittest.TestCase):
    def setUp(self):
        self.gold = [
            {"query_id": "q1", "A": "KEEP", "B": "REVOKE", "last_A": "SUPPORTED"},
            {"query_id": "q2", "A": "CHECK", "B": "CHECK", "last_A": "UNKNOWN"},
        ]
        self.submission = [
            {
                "query_id": "q1",
                "outcome": "delivered",
                "answer": {"A": "KEEP", "B": "REVOKE", "last_A": "SUPPORTED"},
                "usage_event_ids": ["u1"],
                "usage": [{"total_tokens": 10}],
            },
            {
                "query_id": "q2",
                "outcome": "physical_failure",
                "answer": {},
                "usage_event_ids": ["u1", "u2"],
                "usage": [{"total_tokens": 10}, None],
            },
        ]

    def test_failure_stays_in_fixed_denominator(self):
        result = score_rows(self.gold, self.submission)
        self.assertEqual(result["queries"], 2)
        self.assertEqual(result["metrics"]["joint"]["hit"], 1)
        self.assertEqual(result["metrics"]["joint"]["planned"], 2)
        self.assertEqual(result["coverage"]["delivered"], 1)

    def test_usage_is_deduplicated(self):
        result = score_rows(self.gold, self.submission)
        self.assertEqual(result["usage"]["unique_events"], 2)
        self.assertEqual(result["usage"]["known_tokens"], 10)
        self.assertEqual(result["usage"]["unknown_usage_events"], 1)

    def test_missing_id_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "denominator/IDs"):
            score_rows(self.gold, self.submission[:1])

    def test_conflicting_shared_usage_fails(self):
        rows = json.loads(json.dumps(self.submission))
        rows[1]["usage"][0] = {"total_tokens": 11}
        with self.assertRaisesRegex(ValueError, "Conflicting|conflicting"):
            validate_submission_rows(rows)

    def test_illegal_delivered_pair_fails(self):
        rows = json.loads(json.dumps(self.submission))
        rows[0]["answer"]["B"] = "KEEP"
        with self.assertRaisesRegex(ValueError, "malformed"):
            validate_submission_rows(rows)


if __name__ == "__main__":
    unittest.main()

