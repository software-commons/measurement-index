import unittest

from commons_engine import DataError, digest, encode
from measurement.historical import PROFILE, compare
from measurement.reuse import CORE, PROFILE as REUSE
from tests.test_reuse import binding, decision, snapshot


class Historical(unittest.TestCase):
    def setUp(self):
        self.left, self.right = snapshot("start"), snapshot("end")
        self.rule = dict(id="historical", revision=1, operation="delta", use="inspection",
                         dimensions={k: dict(required=True, meaning=k, requires=[]) for k in CORE})
        self.dims = {k: decision("equal") for k in CORE}
        self.a = dict(owner="lab", dataset="cohort", edition="1.0.0", sha256="a" * 64)
        self.b = dict(self.a, edition="2.0.0", sha256="b" * 64)

    def run_pair(self, states=None):
        rule = encode(self.rule)
        doc = encode(dict(profile=REUSE, left=binding(self.left), right=binding(self.right),
                          operation="delta", use="inspection", dimensions=self.dims,
                          rule=dict(id="historical", revision=1, sha256=digest(rule))))
        raw = encode(dict(profile=PROFILE, assessment=digest(doc), left=self.a, right=self.b))
        return compare(raw, digest(raw), doc, encode(self.left), encode(self.right), rule,
                       understood=set(CORE), decisions={} if states is None else states)

    def support(self):
        return {key: "supported" for key in self.run_pair()["bindings"].values()}

    def test_equal_methods_different_protocols(self):
        self.assertEqual(self.left["states"][0]["method"], self.right["states"][0]["method"])
        self.dims["protocol"] = decision("different")
        decisions = self.support()
        result = self.run_pair(decisions)
        self.assertEqual(result["outcome"], "invalid-comparison")
        for state in ("excluded", "conflicting", "unresolved", "unsupported"):
            decisions[result["bindings"]["/right"]] = state
            self.assertEqual(self.run_pair(decisions)["outcome"],
                             "unsupported-interpretation" if state == "unsupported"
                             else "insufficient-evidence")

    def test_no_warrant_carryover(self):
        decisions = self.support()
        result = self.run_pair(decisions)
        self.assertEqual(result["outcome"], "valid-comparison")
        stale = dict.fromkeys(result["review"]["bindings"].values(), "supported")
        self.assertEqual(self.run_pair(stale)["outcome"], "insufficient-evidence")
        self.b["edition"] = "3.0.0"
        fresh = self.run_pair(decisions)
        self.assertTrue(decisions.keys().isdisjoint(fresh["bindings"].values()))
        self.assertEqual(fresh["outcome"], "insufficient-evidence")
        self.a, self.b = self.b, self.a
        self.assertTrue(set(fresh["bindings"].values()).isdisjoint(self.run_pair()["bindings"].values()))

    def test_same_edition_distinct_observations(self):
        self.b = self.a.copy()
        self.assertEqual(self.run_pair(self.support())["outcome"], "valid-comparison")
        for change in (dict(owner="other"), dict(sha256="c"*64)):
            self.b = self.a | change
            with self.assertRaisesRegex(DataError, "ambiguous"):
                self.run_pair()

    def test_bridge_uncertainty(self):
        self.dims["instrument"] = decision("bridged")
        decisions = self.support()
        result = self.run_pair(decisions)
        self.assertEqual(result["outcome"], "valid-comparison")
        del decisions[result["bindings"]["/dimensions/instrument/uncertainty"]]
        self.assertEqual(self.run_pair(decisions)["outcome"], "insufficient-evidence")
