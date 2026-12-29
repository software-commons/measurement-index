"""Small synthetic checks complement the full archive rehearsal."""

import unittest

from commons_engine import encode
from measurement import reference_reader as reader
from research.release import operational as op


class Routing(unittest.TestCase):
    def setUp(self):
        self.records, self.files = {}, {}
        for method, pin in reader.METHODS.items():
            self.files["measurement/records/" + method + ".json"] = encode(
                dict(selector="ref/" + method, sha256=pin))
            self.records[method] = dict(kind="reference", links=[
                dict(id="shared", dependency=True), dict(id="unrelated", dependency=False)])
        self.records["shared"] = dict(kind="operation", links=[dict(id="premise", dependency=True)])
        self.records["premise"] = dict(kind="theory", links=[])
        self.records["unrelated"] = dict(kind="theory", links=[])

    def test_only_prerequisites(self):
        targets, needed = op.routes(self.records, self.files)
        self.assertEqual(targets, {key: key for key in reader.METHODS})
        self.assertEqual(needed, set(reader.METHODS) | {"shared", "premise"})

    def test_missing_and_rebound(self):
        item = self.records.pop("duration")
        with self.assertRaisesRegex(ValueError, "reference scope"):
            op.routes(self.records, self.files)
        self.records["duration"] = item
        self.files["measurement/records/duration.json"] = encode(dict(selector="ref/duration", sha256="0"*64))
        with self.assertRaisesRegex(ValueError, "method drift"):
            op.routes(self.records, self.files)

    def test_immutable_ancestor(self):
        with self.assertRaisesRegex(ValueError, "wrong predecessor"):
            op.project(b"other", {}, "0"*40, "1.0.0-candidate.4")
        with self.assertRaisesRegex(ValueError, "source and edition"):
            op.project(b"other", {}, "main", "1.0.0-candidate.4")
