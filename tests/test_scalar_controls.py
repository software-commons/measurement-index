import unittest

from measurement.expression import evaluate
from research.scalar_controls import SCOPE, report, wire


class ScalarControls(unittest.TestCase):
    def test_replay(self):
        receipt = report()
        self.assertEqual(wire(receipt), wire(report()))
        self.assertEqual(receipt["scope"], "development-only")
        self.assertEqual(receipt["tested"], 108)
        self.assertEqual([r["id"] for r in receipt["controls"] if not r["matched"]], [])
        self.assertEqual(receipt["failed"], 0)
        for op in SCOPE:
            failures = {r["expected"].get("error") for r in receipt["controls"]
                        if r["operation"] == op}
            self.assertEqual(failures, {None, "UnsupportedOperation", "DataError"})

    def test_detect_silent_coercion_and_lost_diagnostics(self):
        def faulty(program, inputs):
            result = evaluate(program, inputs)
            if type(result.get("value")) is bool:
                result["value"] = int(result["value"])
            result["gaps"] = []
            return result

        failures = [r for r in report(reader=faulty)["controls"] if not r["matched"]]
        self.assertTrue(any(r["operation"] == "eq" and not r["expected"]["gaps"] for r in failures))
        self.assertTrue(any(r["operation"] == "add" and r["expected"]["gaps"] for r in failures))

    def test_wrong_visit_and_charge(self):
        def faulty(program, inputs):
            result = evaluate(program, inputs)
            if result["steps"] > 1:
                result["steps"] -= 1
            if len(result["visited"]) < result["nodes"]:
                result["visited"].append("/result/args/1")
            return result

        failures = [r for r in report(reader=faulty)["controls"] if not r["matched"]]
        self.assertEqual({r["operation"] for r in failures}, {"if", "power"})
