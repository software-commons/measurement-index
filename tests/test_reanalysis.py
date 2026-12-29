from fractions import Fraction
import unittest

from commons_engine import DataError, digest, encode, UnsupportedOperation
from measurement.exact import render
from measurement.reanalysis import compare
from research.composite_example import evaluate
from research.reanalysis_example import at, bundle, example, source


def run(first, second, states=None):
    args = bundle(first), bundle(second)
    if states is None:
        keys = compare(*args, decisions={})["bindings"].values()
        states = dict.fromkeys(keys, "supported")
    return compare(*args, decisions=states)


class Reanalysis(unittest.TestCase):
    def test_replay(self):
        a, b = example(), example(True)
        old = bundle(a)
        result = run(a, b)
        self.assertEqual(result["status"], "conditional")
        self.assertEqual(result["previous"]["registration"], "before")
        self.assertEqual(result["current"]["selection"], "after")
        self.assertEqual(result["current"]["purpose"], "exploratory")
        self.assertTrue(result["formula_changed"])
        self.assertTrue(result["recalculated"])
        self.assertFalse(result["inputs_changed"])
        self.assertEqual(set(result["observations"].values()), {"reused"})
        for side, expected in (("previous", Fraction(1, 2)), ("current", Fraction(13, 20))):
            report = result[side]
            self.assertEqual(report["calculation"]["value"], render(expected))
            self.assertEqual(report["output"], digest(encode(dict(
                analysis=report["analysis"], result=report["calculation"]))))
        self.assertEqual(bundle(a), old)
        self.assertNotEqual(result["previous"]["output"], result["current"]["output"])

    def test_timing(self):
        for stamp in (None, at(3), at(5)):
            a, b = example(), example(True)
            b[0]["times"].update(registered=at(1), selected=stamp)
            result = run(a, b)
            self.assertEqual(result["current"]["registration"], "before")
            self.assertEqual(result["status"], "conditional" if stamp == at(5)
                             else "insufficient-evidence")
        for changes in (dict(computed=None), dict(cutoff=at(1)), dict(selected=at(7)),
                        dict(selected=at(32)), dict(access="yesterday")):
            b = example(True)
            b[0]["times"].update(changes)
            with self.assertRaises(DataError):
                run(example(), b)

    def test_later_and_revised(self):
        a, b = example(), example(True)
        b[0]["times"]["cutoff"] = at(5)
        b[0]["activity"] = "additional"
        row = b[0]["inputs"]["x-value"]
        for stamp, expected in ((at(5), "later-collection"), (at(4), "unknown"),
                                (at(1), "earlier-unlisted"), (None, "unknown")):
            row.update(collected=stamp, source=source("other", row["value"], stamp))
            result = run(a, b)
            self.assertEqual(result["observations"]["x-value"], expected)
            self.assertEqual(result["observations"]["y-value"], "reused")
            self.assertFalse(result["recalculated"])
            self.assertEqual(result["status"], "insufficient-evidence" if expected == "unknown"
                             else "conditional")
        row["value"]["value"]["numerator"] = "7"
        row.update(collected=at(2), source=dict(source("x-value", row["value"], at(2)), revision=2))
        with self.assertRaisesRegex(DataError, "archived calculation"):
            run(a, b)
        b[0]["calculation"] = digest(encode(evaluate(7, 2, Fraction(3, 4))))
        self.assertEqual(run(a, b)["observations"]["x-value"], "revised-source")

    def test_changed_records(self):
        a, b = example(), example(True)
        for change in ("value", "collected", "alias", "revision", "formula", "identity"):
            b = example(True)
            row = b[0]["inputs"]["x-value"]
            if change == "value":
                row["value"]["value"]["numerator"] = "99"
            elif change == "collected":
                row["collected"] = at(1)
            elif change == "alias":
                row["source"]["id"] = "alias"
            elif change == "revision":
                row["source"]["sha256"] = "a"*64
            elif change == "formula":
                b[1]["output"] = "x"
            else:
                b[0]["revision"] = 1
            with self.subTest(change=change), self.assertRaises(DataError):
                run(a, b)
        with self.assertRaises(DataError):
            run(a, a)
        with self.assertRaises(DataError):
            run(example(True), a)

    def test_host_authority(self):
        a, b = example(), example(True)
        keys = run(a, b)["bindings"]
        host = dict.fromkeys(keys.values(), "supported")
        for status, result in (("excluded", "incompatible"), ("conflicting", "insufficient-evidence"),
                               ("unsupported", "unsupported-interpretation")):
            self.assertEqual(run(a, b, host | {keys["current/selection"]: status})["status"], result)
        b[0]["purpose"] = "confirmatory"
        self.assertEqual(run(a, b, host)["status"], "insufficient-evidence")
        b[0]["activity"] = "other"
        with self.assertRaises(UnsupportedOperation):
            run(a, b)
