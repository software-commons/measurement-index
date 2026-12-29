from copy import deepcopy
import unittest
from unittest.mock import patch

from research import conflict_replay as replay


class ConflictReplay(unittest.TestCase):
    def test_scope(self):
        data = replay.report()
        self.assertEqual(replay.fingerprint(data),
                         "b2042e85e67a25cdc3b8fead23c50ae42eaf0b79ebd028bd10b5f47c6d4b3a23")
        cases = data["cases"]
        self.assertEqual(len(cases), 14)
        self.assertEqual(cases["count"]["isolated"]["value"]["numerator"], "3")
        self.assertFalse(cases["count"]["actual"]["count_request"]["closed"])
        for op, row in cases.items():
            self.assertEqual(row["actual"]["status"], "insufficient")
            if op == "count":
                continue
            restored = deepcopy(row["request"])
            for path, gap in row["actual"]["gaps"].items():
                *parents, key = path[1:].split("/")
                before, after = row["baseline"], restored
                for p in parents:
                    before, after = before[p], after[p]
                if op in replay.PATHS:
                    self.assertEqual(gap, "conflicting reports")
                    self.assertEqual(after[key], {"missing": gap})
                else:
                    self.assertEqual(gap["status"], "conflicting")
                    self.assertEqual(after[key], gap)
                after[key] = before[key]
            self.assertEqual(restored, row["baseline"])

    def test_refuse_partial_result_or_lost_reason(self):
        for op, reader in (("dot", "calculate"), ("propagate", "propagate")):
            baseline = (replay.linear.request if op == "dot" else replay.linear.covariance_request)(op, "baseline")
            actual = replay.coordinate(op, baseline)["actual"]
            for mutation in (dict(result=0), dict(gaps={}), dict(status="conditional")):
                with self.subTest(op=op, mutation=mutation), patch.object(
                        replay, reader, return_value=dict(actual, **mutation)):
                    with self.assertRaisesRegex(ValueError, "incorrect conflict withholding"):
                        replay.coordinate(op, baseline)
