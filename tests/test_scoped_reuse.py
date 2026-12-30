"""Adverse joins for investigation history. No fixture can produce a complete report."""

import unittest

from research.release.transfer import findings, occurrences


class TransferTests(unittest.TestCase):
    def test_withheld_reappears(self):
        rows = {"08": {"uses": [dict(path="a", index=1, state="withheld")]}}
        with self.assertRaisesRegex(ValueError, "restored withheld"):
            occurrences(rows, {"a": {"uses": [dict(original_index=1)]}}, None)

    def test_narrowing_dropped(self):
        rows = {"ref/r": {"uses": [dict(path="a", index=1, state="retained",
                                        control=None, binding="bound")]}}
        use = dict(original_index=1, reference="ref/r", decision="narrow")
        with self.assertRaisesRegex(ValueError, "lost restriction"):
            occurrences(rows, {"a": {"uses": [use]}}, lambda _: "bound")

    def test_cross_branch(self):
        link = dict(path="a", index=1, state="withheld", control="different")
        rows = {"op/x": {"uses": [link]},
                "op/x/supported": {"uses": [link], "controls": {"expected": {}}}}
        with self.assertRaisesRegex(ValueError, "wrong branch"):
            occurrences(rows, {}, None)

    def test_cannot_count_twice(self):
        link = dict(path="a", index=1, state="withheld")
        with self.assertRaisesRegex(ValueError, "duplicate occurrence"):
            occurrences({"08": {"uses": [link, link]}}, {}, None)

    def test_cannot_raise_holdout_status(self):
        decision = dict(scope="same", status="conditional-investigation")
        with self.assertRaisesRegex(ValueError, "premature transfer"):
            findings({"21": dict(scope="same")}, {"pending": {"21": []}}, {},
                     {"21": decision}, {}, None)

    def test_deferred_dependency(self):
        decision = dict(scope="same", status="conditional-investigation")
        record = dict(body="body", status=decision["status"])
        row = dict(scope="same", body="body", review_triggers={}, direct=["21"])
        scope = dict(pending={"21": []}, records={"op/x": record})
        with self.assertRaisesRegex(ValueError, "deferred premise"):
            findings({"op/x": row}, scope, {}, {"op/x": decision}, {}, None)
