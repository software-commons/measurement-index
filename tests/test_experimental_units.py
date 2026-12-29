import unittest

from commons_engine import digest, encode

from measurement.experimental_units import reconstruct
from research.matched_example import example
from tests.test_matched import support


def read(doc, **decisions):
    raw = encode(doc)
    return reconstruct(raw, digest(raw), decisions=support(doc, **decisions))


class Units(unittest.TestCase):
    def test_relabeling_cannot_create_evidence(self):
        doc = example()
        before = support(doc, independence="supported")
        for key, row in doc["rows"].items():
            row["units"].update(replication=row["pair"], observation=key)
        raw = encode(doc)
        stale = reconstruct(raw, digest(raw), decisions=before)
        self.assertEqual(stale["comparison"]["outcome"], "insufficient-evidence")
        result = read(doc)
        groups = result["groups"]
        self.assertEqual([len(groups[k]) for k in ("observation", "assignment",
                                                    "cluster", "pair", "replication")],
                         [4, 2, 1, 2, 2])
        self.assertEqual(result["shared_across_replications"]["assignment"],
                         {"comparator": ["first", "second"], "treatment": ["first", "second"]})
        self.assertIsNone(result["comparison"]["independent_replications"])
        self.assertIsNone(result["effective_sample_size"])

    def test_nested_and_crossed(self):
        doc = example()
        for key, row in doc["rows"].items():
            row["units"].update(sampling=row["pair"], inference=row["arm"], cluster=row["arm"])
        result = read(doc)
        self.assertEqual(result["groups"]["sampling"], result["groups"]["pair"])
        for cluster in result["groups"]["cluster"].values():
            for sample in result["groups"]["sampling"].values():
                self.assertEqual(len(set(cluster) & set(sample)), 1)
        del doc["rows"]["first-comparator"]
        result = read(doc, independence="supported")
        self.assertEqual(result["groups"]["pair"]["first"], ["first-treatment"])
        self.assertFalse(result["comparison"]["contrasts"])
        self.assertIsNone(result["comparison"]["independent_replications"])
