from copy import deepcopy
from fractions import Fraction as Q
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.transfer import assess, PREMISES
from research.transfer_example import example, pin


def check(doc, states=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions={} if states is None else states)


class Transfer(unittest.TestCase):
    def test_selection_and_conditional_response(self):
        def mix(low, high, high_share):
            return low * (1 - high_share) + high * high_share
        # Identical conditional probabilities, different prevalence.
        for weight, expected in [(Q(1, 4), Q(3, 8)), (Q(3, 4), Q(5, 8))]:
            self.assertEqual(mix(Q(1, 4), Q(3, 4), weight), expected)
        # Identical aggregate, different probabilities in each stratum.
        self.assertEqual(mix(Q(1, 4), Q(3, 4), Q(1, 2)),
                         mix(Q(1, 8), Q(7, 8), Q(1, 2)))
        # Two expected item scores can shift and still cancel in the total.
        self.assertEqual(Q(1, 4) + Q(3, 4), Q(1, 2) + Q(1, 2))

    def test_direction_and_revisions(self):
        doc = example()
        report = check(doc)
        states = dict.fromkeys(report["bindings"].values(), "supported")
        self.assertEqual(report["changed"], ["language", "population"])
        self.assertEqual(check(doc, states)["outcome"], "conditionally-applicable")
        reverse = dict(doc, source=doc["destination"], destination=doc["source"])
        for old in ("supported", "excluded"):
            reused = dict.fromkeys(states, old)
            self.assertEqual(check(reverse, reused)["outcome"], "insufficient-evidence")
        for group in ("source", "destination", "proposal", "claims"):
            for field in doc[group]:
                different = deepcopy(doc)
                different[group][field] = pin("changed")
                self.assertEqual(check(different, states)["gaps"], list(PREMISES))
        identical = dict(doc, destination=doc["source"])
        self.assertEqual(check(identical)["outcome"], "insufficient-evidence")

    def test_unknowns_and_exclusions(self):
        doc = example()
        doc["claims"]["matching"] = {"missing": "strata unavailable"}
        keys = check(doc)["bindings"]
        self.assertNotIn("matching", keys)
        states = dict.fromkeys(keys.values(), "supported")
        self.assertEqual(check(doc, states)["outcome"], "insufficient-evidence")
        states[keys["test-functioning"]] = "conflicting"
        states[keys["overlap"]] = "excluded"
        self.assertEqual(check(doc, states)["outcome"], "excluded")
        states[keys["selection"]] = "unsupported"
        report = check(doc, states)
        self.assertEqual(report["gaps"], ["matching", "test-functioning"])
        self.assertEqual(report["exclusions"], ["overlap"])
        self.assertEqual(report["outcome"], "unsupported-interpretation")
        self.assertNotIn("value", report)

    def test_malformed_or_unfamiliar(self):
        doc = example()
        with self.assertRaises(DataError):
            assess(encode(doc), "0"*64, decisions={})
        with self.assertRaises(UnsupportedOperation):
            check(dict(doc, profile="future"))
        with self.assertRaises(DataError):
            check(dict(doc, approved=True))
        doc["claims"]["matching"] = doc["claims"]["selection"]
        with self.assertRaisesRegex(DataError, "distinct"):
            check(doc)
        doc = example()
        doc["destination"]["method"] = dict(doc["source"]["method"], sha256="1"*64)
        with self.assertRaisesRegex(DataError, "conflicting"):
            check(doc)
