"""Isolate the recovery barrier. The CLI separately exercises real policy and package bytes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research import integrated_shadow as integrated
from research.shadow import Divergence


class IntegratedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(TemporaryDirectory()))
        self.instance = integrated.Integrated()
        self.instance.session.previous = self.instance.session.decisions = object()
        self.pair = dict(result=dict(ok=True, lane="full", inputs={}, history=[]),
                         alternate=dict(ok=True, lane="alternate"),
                         inputs={"a": "b"}, context=dict(root=str(integrated.REPO)), sha256="example",
                         full=dict(ns=1), shadow=dict(ns=2, calls=[], witnesses={}, investigations=dict(
                             reused={}, rebuilt=[])))
        self.pair["result"]["time"] = self.pair["alternate"]["time"] = "test"
        self.enterContext(patch.object(self.instance.session, "compare", return_value=self.pair))
        self.enterContext(patch.object(integrated, "version", return_value="source"))
        self.inventory = self.enterContext(patch.object(integrated, "inventory", return_value=self.pair["inputs"]))
        self.enterContext(patch.object(integrated.shadow, "environment", return_value={}))
        policy = self.enterContext(patch.object(integrated.shadow, "load_policy"))
        policy.return_value.policy_bundle.return_value = integrated.shadow.BUNDLE

    def compare(self):
        return self.instance.compare(self.tmp, "a"*40, self.tmp / "comparison")

    def test_independent_results_reach_packager(self):
        self.enterContext(patch.object(integrated, "OUTPUTS", {"report": integrated.digest(b"same")}))
        with patch.object(integrated, "build", return_value=({"report": b"same"}, None)) as build:
            result = self.compare()
        self.assertEqual([c.args[0]["lane"] for c in build.call_args_list], ["full", "alternate"])
        self.assertEqual(result["full"]["outputs"], result["trial"]["outputs"])
        self.assertIsNone(result["authorization"])

    def rejected(self, outcomes, error=Divergence):
        with patch.object(integrated, "build", side_effect=outcomes), self.assertRaises(error):
            self.compare()
        self.assertIsNone(self.instance.session.previous)
        self.assertIsNone(self.instance.session.decisions)
        with self.assertRaises(Divergence):
            self.compare()

    def test_changed_byte(self):
        self.rejected([({"report": b"a"}, None), ({"report": b"b"}, None)])

    def test_missing_output(self):
        self.rejected([({"report": b"a"}, None), ({}, None)])

    def test_shared_omission(self):
        self.rejected([({}, None)] * 2)

    def test_pair_controls(self):
        common = dict(history=2, batch=2, paths=3, calls=6, full=dict(outputs=integrated.OUTPUTS),
                      trial=dict(outputs=integrated.OUTPUTS), head="a", base="b", manifest="c",
                      runtime={}, environment="same", semantic="d")
        cold = dict(common, hits=0, schemas=0, reused=[], rebuilt=sorted(integrated.DECISIONS))
        warm = dict(common, hits=6, schemas=3, reused=cold["rebuilt"], rebuilt=[])
        self.assertIsNone(integrated.reconcile(cold, warm)["authorization"])
        for field, value in [("batch", None), ("semantic", "other"), ("manifest", "other"),
                             ("hits", 5), ("calls", 5), ("schemas", 2)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                integrated.reconcile(cold, dict(warm, **{field: value}))
        with self.assertRaises(ValueError):
            integrated.reconcile(dict(cold, batch=None), warm)

    def test_stale_acceptance(self):
        self.rejected([({}, ["ValueError", "stale"]), ({}, None)])

    def test_shared_failure(self):
        self.rejected([({}, ["ValueError", "stale"])] * 2, ValueError)

    def test_interrupted(self):
        self.rejected([({"report": b"a"}, None), KeyboardInterrupt()], KeyboardInterrupt)

    def test_drift(self):
        self.inventory.return_value = {"a": "changed"}
        self.rejected([({"report": b"a"}, None)] * 2)
