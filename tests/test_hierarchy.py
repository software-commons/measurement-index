from itertools import combinations
import unittest

from commons_engine import DataError
from tests.test_accounting import example, q, run


class Hierarchy(unittest.TestCase):
    def test_crossing_decompositions(self):
        atoms = {"a1": 6, "a2": 4, "b1": 3, "b2": 2}
        views = {k: {k} for k in atoms}
        views.update(a={"a1", "a2"}, b={"b1", "b2"}, first={"a1", "b1"},
                     second={"a2", "b2"}, both=set(atoms), whole=set(atoms))
        for n in range(4):
            for keys in combinations(views, n):
                doc = dict(example(), parts=list(keys))
                flat = [slice_id for k in keys for slice_id in views[k]]
                if len(flat) != len(set(flat)):
                    with self.assertRaisesRegex(DataError, "duplicate coverage"):
                        run(doc)
                    continue
                result = run(doc)
                self.assertEqual(result["target_slices"], sorted(atoms))
                self.assertEqual(result["part_slices"], {k: sorted(views[k]) for k in keys})
                self.assertEqual(result["known_subtotal"], q(sum(atoms[k] for k in flat)))
                self.assertEqual(result["uncovered"], sorted(atoms.keys() - set(flat)))
                self.assertEqual("total" in result, len(flat) == 4)

    def test_structure_without_additivity(self):
        doc = example()
        doc["basis"]["permission"] = "unknown"
        result = run(doc)
        self.assertEqual(result["part_slices"]["first"], ["a1", "b1"])
        self.assertNotIn("known_subtotal", result)
        self.assertNotIn("total", result)

    def test_unselected_part_still_validated(self):
        doc = example()
        doc.update(target="a", parts=["a"])
        for key in ("identity", "coverage"):
            changed = dict(doc["basis"][key], sha256="b" * 64)
            for target in (doc["basis"], doc["events"]["b"]):
                field = "allocation" if target is doc["basis"] else "source"
                original = target[field]
                target[field] = changed
                with self.assertRaisesRegex(DataError, "conflicting identity"):
                    run(doc)
                target[field] = original
