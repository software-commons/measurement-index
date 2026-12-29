import unittest
from unittest.mock import patch

from research import method_pins as mp


class MethodPins(unittest.TestCase):
    def test_table(self):
        self.assertEqual(mp.verify(), "838d651165156e7a55f0db6362cdd34556f8a9e17c0701c28fd7a88e39f88c59")
        rows = [line.split("|") for line in mp.table().decode().splitlines()[1:]]
        self.assertEqual(len(rows), 27)
        self.assertEqual(len({r[4] for r in rows}), len(rows))
        finite = [r for r in rows if r[0].endswith("finite-support-1.md")]
        self.assertEqual(len(finite), 5)
        aggregation = [r for r in rows if r[0].endswith("/aggregation-1.md")]
        self.assertEqual(len(aggregation), 4)
        self.assertEqual({r[2].split("/")[-1] for r in aggregation},
                         {"aggregate-" + k + "--1.json" for k in
                          ("allocation", "extrema", "fixed-weights", "pooled-means")})
        for row in finite + aggregation:
            self.assertTrue(row[6].endswith("/operational-procedure--1.json"))

    def test_premise_drift(self):
        original = mp.read

        def changed(root, ref):
            record, pin = original(root, ref)
            return record, "0"*64 if ref["id"] == "operational-procedure" else pin

        with patch.object(mp, "read", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "changed method input table"):
                mp.verify()
