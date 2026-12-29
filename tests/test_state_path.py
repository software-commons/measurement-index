import unittest

from commons_engine import DataError
from tests.test_change import example, q, ref, run


class StatePath(unittest.TestCase):
    def test_conflicting_evidence_across_inputs(self):
        for key in ("same", "e", "a", "mapping", "uncertainty"):
            witness = ref(key)
            exposure = dict(unit="s", amount=q(2), evidence=witness)
            continuity = dict(status="bridged", evidence=ref("same"),
                              bridge=ref("mapping"), uncertainty=ref("uncertainty"))
            result = run("rate-of-change", continuity=continuity, exposure=exposure)
            self.assertEqual(result["value"], q("-3/2"))
            exposure["evidence"] = dict(witness, sha256="0"*64)
            with self.assertRaisesRegex(DataError, "conflicting identity"):
                run("rate-of-change", continuity=continuity, exposure=exposure)
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            run(continuity=dict(status="break", evidence=dict(ref("e"), sha256="0"*64)))

    def test_break_with_unchanged_subject(self):
        h = example()
        del h["states"][1]
        with self.assertRaisesRegex(DataError, "predecessor"):
            run(h=h)
        h["states"][-1].update(parents={"a": ref("a")}, interventions=[ref("reset")])
        # Structural validity of a replacement path cannot establish completeness.
        for review, expected in (
                (dict(status="break", evidence=ref("audit")), "invalid-comparison"),
                (dict(status="unresolved", reason="missing step"), "insufficient-evidence")):
            result = run(h=h, continuity=review)
            self.assertEqual(result["status"], expected)
            self.assertNotIn("value", result)

    def test_exposure_and_actor_changes(self):
        h = example()
        h["states"][2].update(actor=ref("other"), interventions=[ref("handoff")])
        for amount, expected in ((1, -3), (2, "-3/2")):
            exposure = dict(amount=q(amount), unit="s", evidence=ref("meter-" + str(amount)))
            self.assertEqual(run("rate-of-change", h=h, exposure=exposure)["value"], q(expected))

    def test_order_information(self):
        x, y = (1, 0, 1, 1), (1, 1, 0, 1)
        self.assertEqual(sorted(x), sorted(y))
        self.assertEqual(x[-1]-x[0], y[-1]-y[0])
        self.assertNotEqual(x.index(0), y.index(0))
        self.assertNotEqual(all(x[-2:]), all(y[-2:]))
