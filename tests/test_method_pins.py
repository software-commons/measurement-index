import unittest
from unittest.mock import patch

from research import method_pins as mp


class MethodPins(unittest.TestCase):
    def test_table(self):
        self.assertEqual(mp.verify(), "a01e077556e9d10e1715a6539a9b45d0932e34842f259f6f6c2a873eadddfa40")
        rows = [line.split("|") for line in mp.table().decode().splitlines()[1:]]
        self.assertEqual(len(rows), 23)
        self.assertEqual(len({r[4] for r in rows}), len(rows))
        finite = [r for r in rows if r[0].endswith("finite-support-1.md")]
        self.assertEqual(len(finite), 5)
        for row in finite:
            self.assertTrue(row[6].endswith("/operational-procedure--1.json"))

    def test_premise_drift(self):
        original = mp.read

        def changed(root, ref):
            record, pin = original(root, ref)
            return record, "0"*64 if ref["id"] == "operational-procedure" else pin

        with patch.object(mp, "read", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "changed method input table"):
                mp.verify()
