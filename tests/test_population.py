import unittest
from fractions import Fraction
from itertools import product

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import render
from measurement.population import PROFILE, account


def check(item):
    raw = encode(item)
    return account(raw, digest(raw))


def frame():
    return dict(profile=PROFILE, frame="allocation@1", closure=dict(closed=True, basis="log@1"),
                opportunities={k: dict(assignment=k, sampling=k, inference=k,
                                       cluster="batch", replication="run") for k in "abcd"},
                observations={k: dict(opportunity="a", repeat=k, event="one")
                              for k in "xyz"},
                sets=[dict(id="attempt", op="predicate", rule="start@1", included=list("ab"),
                           excluded=list("cd"), pending=[]),
                      dict(id="success", op="predicate", rule="finish@2", included=["a"],
                           excluded=list("bcd"), pending=[])],
                proportions={k: dict(numerator="success", denominator=k, estimand="per-" + k)
                             for k in ("attempt", "universe")})


class Population(unittest.TestCase):
    def test_estimands(self):
        r = check(frame())
        self.assertEqual((r["rows"], r["observed_opportunities"]), (3, 1))
        self.assertEqual(r["distinct_labels"]["inference"], 4)
        self.assertEqual(r["distinct_labels"]["replication"], 1)
        self.assertEqual(r["independence"], "unresolved")
        for k, d in [("attempt", 2), ("universe", 4)]:
            self.assertEqual(r["proportions"][k]["value"], render(Fraction(1, d)))

    def test_membership(self):
        for a, b in [("bc", "ad"), ("aa", "cd"), ("ab", "bd"), ("ab", "c"), ("ab", "ce")]:
            x = frame()
            x["sets"][0].update(included=list(a), excluded=list(b))
            with self.assertRaises(DataError):
                check(x)

    def test_incomplete(self):
        x = frame()
        x["sets"][0].update(included=["b"], pending=["a"])
        r = check(x)["proportions"]
        self.assertEqual(r["attempt"]["status"], "insufficient")
        self.assertNotIn("value", r["attempt"])
        self.assertEqual(r["universe"]["status"], "conditional")
        x["closure"]["closed"] = False
        self.assertEqual(check(x)["proportions"]["universe"]["status"], "insufficient")
        x = frame()
        for row in x["sets"]:
            row.update(included=[], excluded=list("abcd"))
        r = check(x)["proportions"]
        self.assertEqual(r["attempt"]["status"], "undefined")
        self.assertEqual(r["universe"]["value"], render(Fraction(0)))

    def test_three_way_algebra(self):
        states = ("included", "excluded", "pending")
        for left, right in product(states, repeat=2):
            x = frame()
            x["proportions"] = {}
            for row, state in zip(x["sets"], (left, right)):
                row.update(included=[], excluded=list("bcd"), pending=[])
                row[state].append("a")
            for op, fn in [("union", lambda a, b: a or b),
                           ("intersection", lambda a, b: a and b),
                           ("difference", lambda a, b: a and not b)]:
                x["sets"][2:] = [dict(id="result", rule="v1", op=op,
                                     left="attempt", right="success")]
                out = check(x)["sets"]["result"]
                def choices(label):
                    return [True, False] if label == "pending" else [label == "included"]
                possible = {fn(a, b) for a, b in product(choices(left), choices(right))}
                self.assertEqual("a" in out["included"], possible == {True})
                self.assertEqual("a" in out["pending"], len(possible) > 1)

    def test_references(self):
        x = frame()
        with self.assertRaises(DataError):
            account(encode(x), "wrong")
        x["sets"].append(dict(id="self", op="union", left="self", right="attempt", rule="v1"))
        with self.assertRaises(DataError):
            check(x)
        x["sets"][-1]["op"] = "pool"
        with self.assertRaises(UnsupportedOperation):
            check(x)
        x = frame()
        x["observations"]["x"]["opportunity"] = "e"
        with self.assertRaises(DataError):
            check(x)
