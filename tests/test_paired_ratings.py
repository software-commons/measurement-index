import unittest
from copy import deepcopy
from itertools import product

from commons_engine import DataError, UnsupportedOperation, digest, encode

from measurement.paired_ratings import summarize
from research.limits_example import pin, q
from research.ratings_example import example


class Ratings(unittest.TestCase):
    def setUp(self):
        self.doc, self.rubric = example()
        self.rows = self.doc["rows"]

    def read(self):
        raw = encode(self.doc)
        return summarize(raw, digest(raw), encode(self.rubric))

    def update(self):
        self.doc["rubric"] = digest(encode(self.rubric))
        for row in self.rows:
            row["rubric"] = self.doc["rubric"]

    def test_all_two_item_tables(self):
        expected = {(-1, -1): "concordant", (1, 1): "concordant",
                    (1, -1): "discordant", (-1, 1): "discordant",
                    (0, -1): "first_only_tied", (0, 1): "first_only_tied",
                    (-1, 0): "second_only_tied", (1, 0): "second_only_tied",
                    (0, 0): "both_tied"}
        order = "zba"
        for a, b, c, d in product(range(3), repeat=4):
            self.rows[0]["ratings"] = dict(first=order[a], second=order[b])
            self.rows[1]["ratings"] = dict(first=order[c], second=order[d])
            result = self.read()
            self.assertEqual(result["agreement"]["equal"], (a == b) + (c == d))
            relation = ((c > a) - (c < a), (d > b) - (d < b))
            counts = result["ordering"]
            self.assertEqual(sum(counts[k] for k in set(expected.values())), 1)
            self.assertEqual(counts[expected[relation]], 1)
            self.assertEqual(counts["fraction"] is None, 0 in relation)

    def test_conditional_denominator(self):
        self.assertEqual(self.read()["agreement"]["fraction"], q(0))
        self.assertEqual(self.read()["ordering"]["fraction"], q(1))
        row = deepcopy(self.rows[0])
        row.update(observation=pin("third"), ratings=dict(first="a", second="b"))
        self.rows.append(row)
        result = self.read()["ordering"]
        self.assertEqual((result["total"], result["strict"]), (3, 2))
        self.assertEqual(result["fraction"], dict(numerator="1", denominator="2"))
        self.rows.reverse()
        self.assertEqual(self.read()["ordering"], result)
        del self.rows[1:]
        self.assertEqual(self.read()["ordering"]["status"], "undefined")
        self.rubric.update(scale="nominal", operations=["equality"])
        self.update()
        self.assertNotIn("ordering", self.read())

    def test_no_implicit_subsetting(self):
        del self.rows[1]["ratings"]["first"]
        result = self.read()
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["complete"], 1)
        self.assertNotIn("ordering", result)
        self.rows[0]["population"] = pin("other")
        result = self.read()
        self.assertEqual(result["status"], "incompatible-scope")
        self.assertTrue(result["gaps"])
        self.assertNotIn("agreement", result)

    def test_malformed_or_unsupported(self):
        for key, value in [("observation", self.rows[0]["observation"]),
                           ("rubric", "0"*64),
                           ("panel", dict(first=pin("first"), second=pin("second") |
                                          {"sha256": pin("first")["sha256"]}))]:
            old = self.rows[1][key]
            self.rows[1][key] = value
            with self.assertRaises(DataError):
                self.read()
            self.rows[1][key] = old
        self.doc["rows"] *= 129
        with self.assertRaises(UnsupportedOperation):
            self.read()
