"""The structural statement can support only the recorded fourth inventory."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.release import combined_projection as c


class Combined(unittest.TestCase):
    def test_wrong_checker_bytes(self):
        with TemporaryDirectory() as folder, patch.object(c.subprocess, "check_output", return_value=b"other"):
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "checker drift"):
                c.extract(root, root)
            self.assertFalse((root / c.CHECKER).exists())

    def test_case_oracle(self):
        raw = (c.lab.REPO / "research/third-cases.json").read_bytes()
        result = c.parse(c.cases(raw))
        self.assertEqual(len(result), 28)
        for row in result:
            self.assertEqual(row["expect"]["status"], "unqualified")
            if row["operation"] in ("check", "select"):
                self.assertEqual(row["inputs"]["minimum"],
                                 dict(positive=0, negative=5, boundary=4, conflict=2**53-1)[row["case"]])
        with self.assertRaisesRegex(ValueError, "case input drift"):
            c.cases(raw + b" ")

    def test_no_inferred_grant(self):
        for row in ({}, c.lab.choice({c.epochs.CLAIM}, "2026-12-29T22:58:43Z"),
                    dict(synthetic=True, outcome="structure-and-recorded-review-qualified")):
            with self.assertRaisesRegex(ValueError, "qualification report"):
                c.project(None, None, None, row)

    def test_new_numbering_preserves_the_case_population(self):
        raw = (c.lab.REPO / "research/third-cases.json").read_bytes()
        structural = c.parse((c.lab.REPO / c.fifth.MANIFEST).read_bytes())
        fourth, fifth = (c.parse(c.cases(raw, flag)) for flag in (True, False))
        self.assertEqual(len(fifth), 28)
        for before, after in zip(fourth, fifth, strict=True):
            expected = deepcopy(before)
            op = expected["operation"]
            if op in ("select", "check") and expected["case"] in ("negative", "boundary"):
                expected["inputs"]["minimum"] += 1
            if op == "lookup":
                expected["expect"]["value"]["facts"]["revision"]["value"] = 5
            if op == "compare":
                expected["expect"]["value"]["revision"].update(left=5, right=5)
            if expected["case"] == "boundary" and op in ("lookup", "compare"):
                value = expected["expect"]["value"]
                facts = structural["records"][expected["inputs"]["id" if op == "lookup" else "left"]]["facts"]
                self.assertEqual(facts["kind"], "specification")
                if op == "lookup":
                    value["facts"]["body_sha256"]["value"] = facts["body_sha256"]
                else:
                    self.assertEqual(expected["inputs"]["left"], expected["inputs"]["right"])
                    value["body_sha256"].update(left=facts["body_sha256"], right=facts["body_sha256"])
            self.assertEqual(after, expected)

    def test_no_extra_authority(self):
        for original in ([], [c.MAP], [c.op.POLICY]*2, [c.MAP, c.op.POLICY]):
            row = deepcopy(original)
            with self.assertRaisesRegex(ValueError, "unexpected policy use"):
                c.replace_basis(row)
            self.assertEqual(row, original)
        valid = [c.op.POLICY, "authority-get"]
        c.replace_basis(valid)
        self.assertEqual(valid, [c.MAP, "authority-get"])

    def test_two_cutoffs(self):
        selection = c.lab.choice({c.epochs.CLAIM}, "2026-12-29T22:58:43Z")
        self.assertIn(c.lab.EDITION_LIMIT, selection["limitations"][0])
        self.assertEqual(selection["research_cutoff"], c.lab.STRUCTURE_LIMIT)
        self.assertLess(c.lab.EDITION_LIMIT, c.lab.STRUCTURE_LIMIT)
