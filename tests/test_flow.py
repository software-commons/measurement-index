import unittest
from fractions import Fraction

from commons_engine import DataError, digest, encode
from measurement.exact import render
from measurement.flow import reconcile
from research.flow_example import example


def check(doc, frame):
    raw = encode(doc)
    return reconcile(raw, digest(raw), encode(frame))


class Flow(unittest.TestCase):
    def test_reentry_and_estimands(self):
        result = check(*example())
        self.assertEqual(result["transitions"][5]["counts"],
                         {"included/included": 2, "included/excluded": 1,
                          "excluded/included": 2, "excluded/excluded": 3})
        for transition in result["transitions"]:
            self.assertEqual(sum(transition["counts"].values()), 8)
        for denominator, n in zip(("universe", "attempted", "successful", "valid"), (8, 5, 3, 4)):
            rate = result["frame"]["proportions"][denominator]
            self.assertEqual(rate["value"], render(Fraction(2, n)))

    def test_unresolved_and_changed_frame(self):
        doc, frame = example()
        row = frame["sets"][2]
        row["pending"].append(row["included"].pop())
        with self.assertRaises(DataError):
            check(doc, frame)
        doc["population"] = digest(encode(frame))
        doc["stages"][2]["reasons"]["e"] = "lost start record"
        report = check(doc, frame)
        self.assertEqual(report["transitions"][2]["counts"]["included/pending"], 1)
        self.assertNotIn("value", report["frame"]["proportions"]["attempted"])

    def test_incomplete_or_ambiguous_history(self):
        for change in ("missing", "repeat", "reason", "rule", "revision"):
            doc, frame = example()
            stages = doc["stages"]
            if change == "missing":
                stages.pop()
            elif change == "repeat":
                stages.append(stages[-1])
            elif change == "reason":
                del stages[0]["reasons"]["a"]
            elif change == "rule":
                stages[0]["rule"] = stages[1]["rule"]
            else:
                frame["sets"][1]["rule"] = frame["sets"][0]["rule"]
                stages[1]["rule"] = dict(stages[0]["rule"], revision=2)
                doc["population"] = digest(encode(frame))
            with self.assertRaises(DataError):
                check(doc, frame)
