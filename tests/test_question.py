from hashlib import sha256
import re
import unittest

from research.ledger import ROOT, SUBJECTS, build
from research.question import CONTROLS, dossier, questions


class ReviewQueue(unittest.TestCase):
    def test_independently_reconciled_scope(self):
        review = (ROOT / "scope-disposition.md").read_bytes()
        self.assertEqual(sha256(review).hexdigest(),
                         "144d391c196d7b65d4e5647525ec440a6b6197ee41139ba186265dff65ccd5d4")
        pins = re.findall(r"^([a-f0-9]{64})  research/(\S+)$", review.decode(), re.M)
        self.assertCountEqual([name for _, name in pins], CONTROLS)
        for digest, name in pins:
            self.assertEqual(sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)
        self.assertEqual(sum(len(row["premises"]) for row in build().values()), 944)

    def test_every_assignment(self):
        ledger = build()
        for subject in SUBJECTS:
            needed, related = questions(subject, ledger)
            self.assertIn(subject, needed)
            self.assertTrue(set(needed) <= SUBJECTS)
            for k in needed:
                self.assertTrue(set(ledger[k]["premises"]) <= set(needed))
            for k in ledger:
                if k.startswith(("gap/", "search/")):
                    self.assertEqual(k in related, any(x in needed for x in ledger[k]["premises"]))
        with self.assertRaises(ValueError):
            questions("op/convert", ledger)

    def test_hypothesis_is_not_authority(self):
        queue = dossier("01")
        self.assertEqual(queue["scope"], "inspection-only")
        self.assertIn("search/scale", queue["related"])
        self.assertIn("V", queue["downstream"])
        self.assertNotIn("V", queue["required"])
        self.assertIn("op/validate-method", queue["downstream"])
        self.assertTrue(all(row["review"] == "open" for row in queue["obligations"].values()))
        for name, digest in queue["records"].items():
            self.assertEqual(sha256((ROOT.parent / name).read_bytes()).hexdigest(), digest)
        for phase in ("research", "review"):
            self.assertIn(f"sces/records/verification/operational-procedure-{phase}--1.json",
                          queue["records"])
        self.assertIn("sces/artifacts/inspections/operational-independent.jsonl", queue["artifacts"])

    def test_previous_failed_derivation_is_retained(self):
        queue = dossier("07")
        links = queue["obligations"]["07"]["claim_links"]
        prior = [link for link in links if link["id"].startswith("rank-")
                 and link["revision"] == 1]
        self.assertTrue(prior)
        for link in prior:
            self.assertIn(f"sces/records/disposition/{link['id']}--1.json", queue["records"])
            self.assertIn(f"sces/records/claim/{link['id']}--2.json", queue["records"])
