import unittest
from itertools import product
from fractions import Fraction

from commons_engine import DataError, digest, encode
from measurement.pooling import PROFILE, verify
from tests.test_sample import SYSTEM, doc, q


def replay(people, groups, membership):
    a, b = encode(people), encode(groups)
    raw = encode(dict(profile=PROFILE, individual=digest(a), grouped=digest(b), membership=membership))
    return verify(raw, digest(raw), a, b, SYSTEM)


class Pooling(unittest.TestCase):
    def setUp(self):
        self.people = doc("mean", [6, 1, 1, 1, 1])
        self.groups = doc("weighted-mean", [6, 1], grain="group-mean", weight_kind="group-size",
                          weights={"0": q(1), "1": q(4)})
        self.members = {str(i): str(int(i > 0)) for i in range(5)}

    def test_exhaustive_two_group_split(self):
        values = (2, -1, 7, 0, 4)
        for labels in product("01", repeat=5):
            if len(set(labels)) < 2:
                continue
            members = {str(i): label for i, label in enumerate(labels)}
            for group in ("0", "1"):
                data = [v for v, label in zip(values, labels) if label == group]
                self.groups["weights"][group] = q(len(data))
                self.groups["values"][group] = q(Fraction(sum(data), len(data)))
            result = replay(doc("mean", values, scale="interval"),
                            dict(self.groups, scale="interval"), members)
            self.assertEqual(result["value"], q(Fraction(12, 5)))
            self.assertEqual(result["denominator"], q(5))

    def test_reject_substitution_and_offset_errors(self):
        self.assertEqual(replay(self.people, self.groups, self.members)["value"], q(2))
        for changes in (dict(weight_kind="relative"), dict(weights={"0": q(1), "1": q(1)}),
                        dict(values={"0": q(2), "1": q(2)}), dict(scale="interval")):
            with self.assertRaises(DataError):
                replay(self.people, self.groups | changes, self.members)
        for membership in ({"5": "1"}, {"0": "2"}, {"0": "1"}):
            with self.assertRaises(DataError):
                replay(self.people, self.groups, self.members | membership)

    def test_report_all_gaps(self):
        self.people["closed"] = False
        del self.people["values"]["1"]
        del self.groups["weights"]["1"]
        del self.members["2"]
        result = replay(self.people, self.groups, self.members)
        self.assertEqual(result["status"], "insufficient")
        self.assertEqual(result["missing_membership"], ["2"])
        self.assertEqual(result["open_frames"], ["individual"])
        self.assertTrue(all(result["gaps"].values()))
        self.assertNotIn("value", result)

    def test_empty(self):
        groups = doc("weighted-mean", [], weights={}, weight_kind="group-size", grain="group-mean")
        self.assertEqual(replay(doc("mean"), groups, {})["status"], "undefined")
