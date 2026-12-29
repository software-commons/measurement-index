from fractions import Fraction
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.accounting import PROFILE, reconcile
from measurement.exact import render
from measurement.units import PROFILE as UNITS


def q(x):
    return render(Fraction(x))


def ref(k):
    return dict(id=k, revision=1, sha256=digest(encode({"key": k})))


SYSTEM = encode(dict(profile=UNITS, edges=[], units={"u": dict(
    kind="cost", basis="synthetic", origin="absolute", dimension={"money": q(1)})}))


def event(k, amount):
    return dict(source=ref(k), origin="measured", amount=q(amount),
                shares={k+"1": dict(beneficiary="first", fraction=q("3/5")),
                        k+"2": dict(beneficiary="second", fraction=q("2/5"))},
                residual=dict(id=k+"0", fraction=q(0), reason="fully allocated"))


def example():
    refs = {k: ref(k) for k in ("identity", "additivity", "allocation", "valuation", "coverage")}
    basis = dict(unit="u", quantity="cost", resource="charges", subject="project",
                 period="window", meter="book", scope="all", axis="event", closed=True,
                 permission="additive", **refs)
    return dict(profile=PROFILE, system=digest(SYSTEM), basis=basis,
                events={"a": event("a", 10), "b": event("b", 5)},
                groups=[dict(id="first", members=["a1", "b1"]),
                        dict(id="second", members=["a2", "b2"]),
                        dict(id="both", members=["first", "second"]),
                        dict(id="whole", members=["a", "b"])],
                target="whole", parts=["first", "second"])


def run(doc):
    raw = encode(doc)
    return reconcile(raw, digest(raw), SYSTEM)


class Accounting(unittest.TestCase):
    def test_exhaustive(self):
        for parts in (["a", "b"], ["first", "second"], ["both"], ["a2", "b", "a1"]):
            r = run(dict(example(), parts=parts))
            self.assertEqual(r["total"], q(15))
            self.assertEqual(r["charged"], ["a1", "a2", "b1", "b2"])
        x = example()
        x["events"]["b"]["origin"] = "counterfactual"
        self.assertEqual(run(x)["origins"], ["counterfactual", "measured"])
        self.assertEqual(run(x)["by_origin"], {"measured": q(10), "counterfactual": q(5)})

    def test_no_permission(self):
        for state, expected in (("unknown", "insufficient"), ("prohibited", "incompatible")):
            x = example()
            x["basis"]["permission"] = state
            r = run(x)
            self.assertEqual(r["status"], expected)
            self.assertNotIn("known_subtotal", r)
            self.assertNotIn("total", r)

    def test_overlap_and_scope(self):
        for parts in (["a", "a1"], ["first", "a"], ["whole", "both"], ["a1", "a1"]):
            with self.assertRaisesRegex(DataError, "duplicate coverage"):
                run(dict(example(), parts=parts))
        with self.assertRaisesRegex(DataError, "outside target"):
            run(dict(example(), target="first", parts=["b2"]))
        x = example()
        x["groups"].append(dict(id="bad", members=["bad"]))
        with self.assertRaises(DataError):
            run(x)

    def test_receipts(self):
        for changes in (dict(id="a"), dict(sha256=ref("a")["sha256"])):
            x = example()
            x["events"]["b"]["source"].update(changes)
            with self.assertRaisesRegex(DataError, "reused"):
                run(x)

    def test_incomplete(self):
        r = run(dict(example(), parts=["first"]))
        self.assertEqual(r["known_subtotal"], q(9))
        self.assertEqual(r["uncovered"], ["a2", "b2"])
        self.assertNotIn("total", r)
        x = example()
        x["basis"]["closed"] = False
        self.assertNotIn("total", run(x))
        x = example()
        del x["events"]["b"]["amount"]
        x["events"]["b"]["missing"] = "unavailable"
        r = run(x)
        self.assertEqual(r["known_subtotal"], q(10))
        self.assertEqual(set(r["missing"]), {"b1", "b2"})
        self.assertNotIn("total", r)

    def test_residual(self):
        x = example()
        for changes in (dict(target="a0", parts=["b0"]), dict(parts=["whole", "a0"])):
            with self.assertRaisesRegex(DataError, "zero residual"):
                run(dict(x, **changes))
        a = x["events"]["a"]
        a["shares"]["a2"]["fraction"] = q("1/5")
        with self.assertRaises(DataError):
            run(x)
        a["residual"]["fraction"] = q("1/5")
        r = run(x)
        self.assertEqual(r["uncovered"], ["a0"])
        self.assertEqual(r["known_subtotal"], q(13))
        self.assertEqual(run(dict(x, parts=["a0", "both"]))["total"], q(15))
        a["shares"]["a2"]["fraction"] = q(1)
        a["residual"]["fraction"] = q("-3/5")
        with self.assertRaises(DataError):
            run(x)

    def test_semantics(self):
        x = example()
        x["events"]["b"]["origin"] = "modeled"
        r = run(dict(x, parts=["a"]))
        self.assertEqual(r["by_origin"], {"measured": q(10)})
        self.assertEqual(r["origins"], ["measured", "modeled"])
        x["basis"]["quantity"] = "stock"
        with self.assertRaises(DataError):
            run(x)
        x = example()
        x["events"]["b"]["origin"] = "unknown-kind"
        with self.assertRaises(UnsupportedOperation):
            run(x)
