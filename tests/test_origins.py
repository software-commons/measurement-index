import unittest
from copy import deepcopy
from unittest.mock import Mock

from research.origins import collisions, inspect_use


class Origins(unittest.TestCase):
    def setUp(self):
        self.claim = dict(kind="claim", id="instrument", revision=1,
                          scope={"population": "pilot"}, category="descriptive",
                          limitations=["Protocol only"], conditions=["Seated"])
        self.key = ("claim", "instrument", 1)
        source = ("source", "procedure", 1)
        self.registry = Mock(now=object(), records={self.key: deepcopy(self.claim),
                                                    source: {"published": "2020"}},
                             graph={self.key: [source]})
        self.registry.record_digest.return_value = "a" * 64
        self.registry.lineage.return_value = {("origin", "primary")}

    def test_exact(self):
        self.assertEqual(inspect_use(self.registry, self.claim, "a" * 64), {("origin", "primary")})
        self.registry.check_eligibility.assert_called_once_with(self.key, self.registry.now)
        self.registry.lineage.assert_called_once_with(self.key, self.claim, self.registry.now)

    def test_protocol_boundaries(self):
        for change in (dict(scope={"population": "all"}), dict(category="observed"),
                       dict(conditions=[]), dict(limitations=[]), dict(revision=True),
                       dict(revision=2), dict(application="valid")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                inspect_use(self.registry, self.claim | change, "a" * 64)
        with self.assertRaisesRegex(ValueError, "pin"):
            inspect_use(self.registry, self.claim, "b" * 64)

    def test_unqualified_and_indirect(self):
        self.registry.check_eligibility.side_effect = ValueError("withdrawn")
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            inspect_use(self.registry, self.claim, "a" * 64)
        self.registry.check_eligibility.side_effect = None
        self.registry.graph[self.key].append(("claim", "process-need", 1))
        self.registry.records[("claim", "process-need", 1)] = {}
        with self.assertRaisesRegex(ValueError, "discovery-only"):
            inspect_use(self.registry, self.claim, "a" * 64)

    def test_overlap_is_pairwise(self):
        source = ("origin", "study")
        copy = ("bytes", "d" * 64)
        self.assertEqual(collisions({"a": {source}, "b": {copy, source},
                                     "c": {copy}, "d": {("origin", "other")}}),
                         [("a", "b", [source]), ("b", "c", [copy])])
        with self.assertRaises(ValueError):
            collisions({"missing": set()})
