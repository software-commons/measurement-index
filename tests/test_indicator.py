"""A decrease in a structural indicator cannot determine subsequent effort."""

import unittest

from commons_engine import digest, encode
from tests.test_proxy import check, example, ref, supported


class Indicator(unittest.TestCase):
    def test_structural_decrease(self):
        # Enumerated sets, same counting rule and boundary on both snapshots.
        before, after = {"a", "b", "c", "d"}, {"a", "b", "c"}
        change = len(after) - len(before)
        self.assertEqual(change, -1)
        observation = dict(before=sorted(before), after=sorted(after), change=change)
        doc = example()
        doc["direct"]["observation"] = dict(ref("comparison"), sha256=digest(encode(observation)))
        for section in ("requested", "validated"):
            doc[section].update(indicator=ref("change-in-count"),
                                construct=ref("maintenance-effort"),
                                purpose=ref("predict-followup-effort"),
                                horizon=ref("next-change"))
        doc["alternatives"]["hidden work"] = ref("work-moved-outside-boundary")
        doc["claims"]["relationship"] = {"missing": "no follow-up validation"}
        states = supported(doc)
        report = check(doc, **states)
        self.assertEqual(report["direct_status"], "supported")
        self.assertEqual(report["gaps"], ["relationship"])
        self.assertEqual(report["outcome"], "insufficient-evidence")
        self.assertNotIn("value", report)
        # Either future remains consistent with the same count change.
        self.assertEqual({next_hours < 4 for next_hours in (2, 6)}, {False, True})
        doc["claims"]["relationship"] = ref("new-validation")
        self.assertEqual(check(doc, **states)["outcome"], "insufficient-evidence")
        states = supported(doc)
        key = check(doc)["bindings"]["/alternatives/hidden work"]
        states[key] = "conflicting"
        self.assertEqual(check(doc, **states)["outcome"], "insufficient-evidence")
        states[key] = "supported"
        self.assertEqual(check(doc, **states)["outcome"], "conditionally-applicable")
        doc["requested"]["horizon"] = ref("next-year")
        changed = check(doc, **states)
        self.assertEqual(changed["direct_status"], "supported")
        self.assertEqual(changed["outside"], ["horizon"])
        self.assertEqual(changed["outcome"], "insufficient-evidence")
