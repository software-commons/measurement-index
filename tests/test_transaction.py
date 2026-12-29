"""Synthetic development checks. No empirical price, policy or consumer approval."""

from fractions import Fraction
import unittest

from commons_engine import digest, encode
from measurement.context import PROFILE, match
from measurement.exact import render
from research.limits_example import pin, q
from research.outcome_example import example
from tests.test_outcome_cost import run


def batch(divisor="completed", charges=(100,)):
    request, ledger, system, population = example()
    ids = [f"t{i}" for i in range(100)]
    population["opportunities"] = {
        k: dict(assignment=k, sampling=k, inference=k, cluster="batch", replication="one")
        for k in ids}
    population["sets"] = [dict(id="completed", op="predicate", rule="settled",
                               included=ids[:80], excluded=ids[80:], pending=[])]
    population["proportions"] = {
        "delivered": dict(numerator=divisor, denominator="universe", estimand=divisor)}
    request["proportion"] = "delivered"
    request["scope"]["denominator"] = pin(divisor)
    ledger["events"] = {}
    for n, amount in enumerate(charges):
        key = f"bill-{n}"
        shares = {f"{key}-{k}": dict(beneficiary=k, fraction=render(Fraction(1, 100)))
                  for k in ids}
        ledger["events"][key] = dict(source=pin(f"{key}-amount-{amount}"), origin="billed",
                                     amount=q(amount), shares=shares,
                                     residual=dict(id=f"rest-{n}", fraction=q(0), reason="closed"))
    ledger.update(groups=[dict(id="batch", members=list(ledger["events"]))],
                  target="batch", parts=["batch"])
    request.update(ledger=digest(encode(ledger)), population=digest(encode(population)))
    return request, ledger, system, population


def descriptor(inputs):
    request = inputs[0]
    return dict(unit=request["unit"], basis=request["origin"],
                denominator=digest(encode(request["scope"]["denominator"])),
                price=digest(encode(request["scope"]["price_basis"])))


def compatibility(a, b):
    # Fixed rule for this fixture, supplied separately from the two records.
    dimensions = ("unit", "basis", "denominator", "price")
    conditions = {k: dict(meaning=k, relation="same-label", requires=[]) for k in dimensions}
    scope = dict(operation="compare", use="same-accounting-basis")
    raw = encode(dict(scope, profile=PROFILE, conditions=conditions))
    return match(raw, digest(raw), encode(dict(scope, left=a, right=b)), understood=set(dimensions))


class Transaction(unittest.TestCase):
    def test_target(self):
        attempted, completed = batch("universe"), batch()
        self.assertEqual(run(attempted)["per_outcome"], q(1))
        self.assertEqual(run(completed)["per_outcome"], render(Fraction(5, 4)))
        result = compatibility(descriptor(attempted), descriptor(completed))
        self.assertEqual(result["outcome"], "invalid-comparison")
        self.assertEqual(result["exclusions"], ["denominator"])

    def test_price_basis(self):
        a, b = descriptor(batch()), descriptor(batch(charges=(120,)))
        self.assertEqual(compatibility(a, b)["outcome"], "valid-comparison")
        b["price"] = dict(status="unknown", reason="missing price year")
        self.assertEqual(compatibility(a, b)["outcome"], "insufficient-evidence")
        self.assertNotIn("per_outcome", run(batch(), valuation="unresolved"))
        b["price"] = a["price"]
        b["unit"] = "other-currency"
        self.assertEqual(compatibility(a, b)["outcome"], "invalid-comparison")

    def test_split_and_counterfactual(self):
        inputs = batch(charges=(60, 40))
        self.assertEqual(run(inputs)["per_outcome"], run(batch())["per_outcome"])
        other = inputs[1]["events"]["bill-1"]
        del other["amount"]
        other.update(source=pin("unpriced"), missing="unpriced")
        result = run(inputs)
        self.assertEqual(result["ledger"]["known_subtotal"], q(60))
        self.assertEqual(result["status"], "insufficient-evidence")
        self.assertNotIn("per_outcome", result)
        del other["missing"]
        other.update(source=pin("what-if"), amount=q(40), origin="counterfactual")
        result = run(inputs)
        self.assertEqual(result["ledger"]["by_origin"], {"billed": q(60), "counterfactual": q(40)})
        self.assertEqual(result["status"], "incompatible")
        self.assertNotIn("per_outcome", result)
