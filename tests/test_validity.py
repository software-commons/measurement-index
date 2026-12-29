import unittest

from tests.test_proxy import check, example, ref, supported


class Validity(unittest.TestCase):
    def test_repeatable_but_underdetermined(self):
        # Identical repeated indicator readings, opposite latent orderings.
        indicator = (1, 2, 3)
        repeated = (indicator, indicator)
        self.assertEqual(repeated[0], repeated[1])
        targets = (indicator, indicator[::-1])
        self.assertEqual([row[0] < row[-1] for row in targets], [True, False])
        doc = example()
        doc["alternatives"] = {"irrelevant feature": ref("irrelevant")}
        doc["claims"]["relationship"] = {"missing": "only repeated readings"}
        report = check(doc, **supported(doc))
        self.assertEqual(report["direct_status"], "supported")
        self.assertEqual(report["outcome"], "insufficient-evidence")
        self.assertEqual(report["gaps"], ["relationship"])
        self.assertNotIn("value", report)

    def test_reject_negative_transfer_and_changed_warrant(self):
        for field in ("context", "population", "method", "purpose"):
            with self.subTest(field=field):
                doc = example()
                states = supported(doc)
                states[check(doc)["bindings"]["relationship"]] = "excluded"
                self.assertEqual(check(doc, **states)["outcome"], "excluded")
                doc["requested"][field] = ref("another")
                report = check(doc, **states)
                self.assertEqual(report["outside"], [field])
                self.assertEqual(report["outcome"], "insufficient-evidence")
                self.assertEqual(report["exclusions"], ["relationship"])
                doc["validated"][field] = ref("another")
                updated = check(doc, **states)
                self.assertFalse(updated["outside"])
                self.assertIn("relationship", updated["gaps"])
                self.assertFalse(updated["exclusions"])
                self.assertEqual(updated["outcome"], "insufficient-evidence")
