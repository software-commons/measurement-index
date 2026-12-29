import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.outcome_cost import assess, binding, PREMISES
from research.limits_example import pin, q
from research.outcome_example import example


def prepare(inputs):
    ledger, system, frame = map(encode, inputs[1:])
    request = encode(dict(inputs[0], ledger=digest(ledger), population=digest(frame)))
    return request, digest(request), ledger, system, frame


def run(inputs, **states):
    args = prepare(inputs)
    decisions = {binding(args[1], k): states.get(k, "supported") for k in PREMISES}
    return assess(*args, decisions=decisions)


class OutcomeCost(unittest.TestCase):
    def test_complete_cost(self):
        inputs = example()
        result = run(inputs)
        self.assertEqual(result["status"], "conditional")
        self.assertEqual(result["per_outcome"], q(50))
        self.assertEqual(result["success_count"], 2)
        self.assertEqual(result["exposure_count"], 3)
        self.assertEqual(result["ledger"]["charged"], ["a", "admin", "b", "c"])
        # Extra rows on one delivery do not create new qualifying outcomes.
        inputs[3]["observations"] = {k: dict(opportunity="a", repeat=k, event="a")
                                      for k in ("first", "second")}
        self.assertEqual(run(inputs)["per_outcome"], q(50))

    def test_narrow_ledger_cannot_drop_failed_or_shared_cost(self):
        for omit in ("b", "admin"):
            inputs = example()
            ledger = inputs[1]
            ledger.update(groups=[dict(id="narrow", members=[x for x in ("a", "b", "c", "admin")
                                                            if x != omit])],
                          target="narrow", parts=["narrow"])
            result = run(inputs)
            self.assertEqual(result["ledger"]["status"], "conditional")
            self.assertEqual(result["omitted"], [omit])
            self.assertNotIn("per_outcome", result)
        ledger.update(target="bill", parts=["bill", "a"])
        with self.assertRaisesRegex(DataError, "duplicate coverage"):
            run(inputs)

    def test_unknown_and_residual(self):
        inputs = example()
        event = inputs[1]["events"]["bill"]
        event["residual"]["fraction"] = event["shares"].pop("admin")["fraction"]
        self.assertEqual(run(inputs)["residual"], ["rest"])
        self.assertNotIn("per_outcome", run(inputs))
        inputs = example()
        event = inputs[1]["events"]["bill"]
        del event["amount"]
        event["missing"] = "no-invoice"
        self.assertEqual(run(inputs)["status"], "insufficient-evidence")
        self.assertNotIn("per_outcome", run(inputs))

    def test_explicit_free_attempt(self):
        inputs = example()
        inputs[1]["events"]["bill"]["shares"]["b"]["beneficiary"] = "a"
        result = run(inputs)
        self.assertEqual(result["unaccounted"], ["b"])
        self.assertNotIn("per_outcome", result)
        inputs[0]["uncharged"]["b"] = pin("free-b")
        self.assertEqual(run(inputs)["per_outcome"], q(50))
        inputs[0]["uncharged"]["a"] = pin("free-a")
        with self.assertRaises(DataError):
            run(inputs)

    def test_origin(self):
        for origin in ("modeled", "derived", "counterfactual", "extrapolated"):
            inputs = example()
            inputs[1]["events"]["bill"]["origin"] = origin
            result = run(inputs)
            self.assertEqual(result["status"], "incompatible")
            self.assertNotIn("per_outcome", result)
            inputs[0]["origin"] = origin
            self.assertEqual(run(inputs)["per_outcome"], q(50))
        inputs[0]["origin"] = "opaque"
        with self.assertRaises(UnsupportedOperation):
            run(inputs)

    def test_bad_basis(self):
        for key, value in (("quantity", "hours"), ("unit", "dollar"), ("overhead", "b"),
                           ("proportion", "unknown")):
            inputs = example()
            inputs[0][key] = value
            with self.assertRaises(DataError):
                run(inputs)
        inputs = example()
        inputs[1]["basis"]["permission"] = "prohibited"
        self.assertEqual(run(inputs)["status"], "incompatible")
        inputs[1]["basis"]["permission"] = "unknown"
        self.assertEqual(run(inputs)["status"], "insufficient-evidence")

    def test_denominator(self):
        inputs = example()
        successes = inputs[3]["sets"][0]
        successes.update(included=[], excluded=list("abc"))
        self.assertEqual(run(inputs)["status"], "undefined")
        successes.update(excluded=list("ab"), pending=["c"])
        self.assertEqual(run(inputs)["status"], "insufficient-evidence")
        inputs = example()
        inputs[3]["closure"]["closed"] = False
        self.assertNotIn("per_outcome", run(inputs))

    def test_review(self):
        inputs = example()
        for k in PREMISES:
            for state, status in (("unsupported", "unsupported-interpretation"),
                                  ("excluded", "incompatible"),
                                  ("conflicting", "insufficient-evidence")):
                self.assertEqual(run(inputs, **{k: state})["status"], status)
        args = prepare(inputs)
        old = {binding(args[1], k): "supported" for k in PREMISES}
        inputs[3]["frame"] = "elsewhere"
        revised = prepare(inputs)
        self.assertNotIn("per_outcome", assess(*revised, decisions=old))
        with self.assertRaises(DataError):
            assess(*args[:-1], revised[-1], decisions=old)
