from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research import selection_lab as lab, selection_projection as projection


class Rehearsal(unittest.TestCase):
    def setUp(self):
        self.claims = [dict(id=f"item-{i}", kind="claim", revision=1) for i in range(218)]
        self.evidence = {c["id"]: dict(locator="sces:claim/" + c["id"], status="provisional",
                                       revision="1") for c in self.claims}
        self.evidence["mi-local-structure"] = {"status": "local"}

    def test_complete(self):
        projection.bind(self.evidence, self.claims)
        self.assertEqual(self.evidence.pop("mi-local-structure"), {"status": "local"})
        self.assertEqual({item["status"] for item in self.evidence.values()}, {"supported"})

    def test_refuse_partial_or_wrong_binding(self):
        initial = deepcopy(self.evidence)
        for replacement in ([], [self.claims[0]], [dict(self.claims[-1], revision=2)],
                            [dict(self.claims[-1], kind="source")], [dict(self.claims[-1], revision=True)]):
            with self.assertRaises(ValueError):
                projection.bind(self.evidence, self.claims[:-1] + replacement)
            self.assertEqual(self.evidence, initial)
        for field, value in (("status", "unsupported"), ("locator", "sces:claim/item-1")):
            items = deepcopy(initial)
            items["item-217"][field] = value
            with self.assertRaises(ValueError):
                projection.bind(items, self.claims)
            self.assertEqual(items["item-0"]["status"], "provisional")

    def test_external_only_and_pinned(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for path in (root, lab.REPO / "never-create-here"):
                with self.assertRaisesRegex(ValueError, "new external"):
                    lab.prepare(path)
            report = root / lab.REPORT
            report.parent.mkdir(parents=True)
            report.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "different report"):
                projection.verify(root, b"", "0" * 64)
            with self.assertRaisesRegex(ValueError, "different evidence inventory"):
                projection.verify(root, b"", lab.digest(b"{}"))
            with self.assertRaisesRegex(ValueError, "unsafe path"):
                projection.read(root, "../outside")
        with self.assertRaisesRegex(ValueError, "different rehearsal ancestor"):
            projection.project(b"", self.claims)
