from unittest import TestCase

from research.scientific_premises import local_uses, occurrences, pin


class Premises(TestCase):
    def setUp(self):
        self.rows = {"08": dict(scoped_basis="effective")}
        self.use = dict(subject="08", original_index=4, basis="effective", use="bounded")
        self.binding = dict(path="claim", index=4, binding=pin(self.use), state="retained")
        self.row = dict(retained_leads={"claim": {}}, excluded_leads={"other": "withheld"},
                        uses=[self.binding])

    def collect(self, *uses):
        return occurrences(dict(bindings={"claim": dict(uses=uses)}), self.rows)

    def test_exclusions_and_pending_subject(self):
        pending = dict(self.use, subject="21", basis=None, original_index=3)
        found = self.collect(pending, self.use)
        self.assertEqual(found, {("claim", 4): self.use})
        self.row["uses"].append(dict(path="other", index=5, state="withheld"))
        self.assertEqual(local_uses("08", self.row, found), {"claim": self.use})
        self.assertEqual(found, {})
        with self.assertRaisesRegex(ValueError, "restored exclusion"):
            local_uses("08", self.row, self.collect(self.use) | {("other", 5): pending})

    def test_basis_identity_and_role(self):
        for use in (dict(self.use, basis="historical"), dict(self.use, use="")):
            with self.assertRaisesRegex(ValueError, "changed subject use"):
                self.collect(use)
        with self.assertRaisesRegex(ValueError, "changed subject use"):
            self.collect(self.use, self.use)
        for use in (dict(self.use, use="expanded"), dict(self.use, original_index=3)):
            with self.assertRaisesRegex(ValueError, "unmatched occurrence"):
                local_uses("08", self.row, self.collect(use))
        with self.assertRaisesRegex(ValueError, "lead occurrence coverage"):
            local_uses("08", dict(self.row, retained_leads={}), self.collect(self.use))
