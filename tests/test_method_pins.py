import unittest
from unittest.mock import patch

from research import method_pins as mp


class MethodPins(unittest.TestCase):
    def test_table(self):
        self.assertEqual(mp.verify(), "a213afcfa40e32878d1b8ab5634fdab9b2136c99c6ba61c6c3d34e6991de9f16")
        rows = [line.split("|") for line in mp.table().decode().splitlines()[1:]]
        self.assertEqual(len(rows), 42)
        self.assertEqual(len({r[4] for r in rows}), len(rows))
        finite = [r for r in rows if r[0].endswith("finite-support-1.md")]
        self.assertEqual(len(finite), 5)
        aggregation = [r for r in rows if r[0].endswith("/aggregation-1.md")]
        self.assertEqual(len(aggregation), 4)
        self.assertEqual({r[2].split("/")[-1] for r in aggregation},
                         {"aggregate-" + k + "--1.json" for k in
                          ("allocation", "extrema", "fixed-weights", "pooled-means")})
        scalar = [r for r in rows if r[0].endswith("/scalar-1.md")]
        self.assertEqual({r[2].split("/")[-1] for r in scalar},
                         {"scalar-" + k + "--1.json" for k in
                          ("additive", "multiplicative", "power", "order", "completion", "selection")})
        series = [r for r in rows if r[0].endswith("/series-1.md")]
        self.assertEqual({r[2].split("/")[-1] for r in series},
                         {"series-" + k + "--1.json" for k in
                          ("conversion", "membership", "containment", "dominance", "normalization")})
        coords = [r for r in rows if r[0].endswith("/coordinates-1.md")]
        self.assertEqual({r[2].split("/")[-1] for r in coords},
                         {"coordinates-" + k + "--1.json" for k in
                          ("pairing", "contraction", "matrix", "propagation")})
        for row in finite + aggregation + scalar + series + coords:
            self.assertTrue(row[6].endswith("/operational-procedure--1.json"))

    def test_premise_drift(self):
        original = mp.read

        def changed(root, ref):
            record, pin = original(root, ref)
            return record, "0"*64 if ref["id"] == "operational-procedure" else pin

        with patch.object(mp, "read", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "changed method input table"):
                mp.verify()
