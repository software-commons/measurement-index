"""Adverse joins for investigation history. No fixture can produce a complete report."""

import unittest

from research.release.transfer import findings, occurrences
from research.release.operational_checks import reference_scope, single_gaps


class ReferenceRestrictions(unittest.TestCase):
    def setUp(self):
        self.ref = dict(id="x", revision=2, sha256="a"*64)
        self.definition = dict(evidence=[dict(claim=self.ref, use="illustration")])
        self.use = dict(decision="narrow", reason="illustration", reference="ref/example",
                        definition="pin", use="illustration")

    def scope(self, *uses):
        bindings = {"sces/records/claim/x--2.json": dict(uses=uses)}
        return reference_scope("ref/example", dict(sha256="pin"), self.definition, bindings)

    def test_consequences(self):
        self.assertEqual(self.scope(self.use), 1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.scope(self.use, self.use)
        with self.assertRaisesRegex(ValueError, "unbound"):
            self.scope(dict(self.use, definition="previous"))
        self.definition["evidence"][0]["use"] = "proof"
        with self.assertRaisesRegex(ValueError, "lost narrowed wording"):
            self.scope(dict(self.use, use="proof"))

    def test_single_loss(self):
        def check_gap(**overrides):
            def trial(resolve):
                self.assertIsNone(resolve("x", 2))
                self.assertEqual(resolve("x", 1), b"other")
                result = dict(unresolved=[self.ref], missing=[], status="insufficient",
                              reason="missing records")
                return result | overrides
            single_gaps(trial, self.definition, {}, lambda *_: b"other", None, False, False)
        check_gap()
        with self.assertRaisesRegex(ValueError, "wrong gap"):
            check_gap(unresolved=[dict(self.ref, revision=1)])
        for field in ("result", "calculation", "value", "lower_bound"):
            with self.assertRaisesRegex(ValueError, "escaped"):
                check_gap(**{field: 0})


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
