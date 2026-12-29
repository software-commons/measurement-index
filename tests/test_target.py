from pathlib import Path
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse
from measurement.target import compare, PROFILE, ROLES


def ref(label):
    return dict(id="synthetic/local/" + label, revision=1, sha256=digest(encode(label)))


def target(**overrides):
    labels = ("transaction", "latency", "time", "steady", "enrolled", "submit-first",
              "attempted", "invalid-clock", "finite-mean")
    return dict(dict(profile=PROFILE, form="quantity",
                     **{k: ref(v) for k, v in zip(ROLES, labels, strict=True)}), **overrides)


def resolved(*docs):
    return {(doc["form"], role, digest(encode(doc[role]))) for doc in docs
            for role in ROLES if role in doc and "id" in doc[role]}


def check(a, b, understood=None, pin=None):
    x, y = encode(a), encode(b)
    return compare(x, digest(x), y, pin or digest(y),
                   understood=resolved(a, b) if understood is None else understood)


class Target(unittest.TestCase):
    def test_equal_is_conditional(self):
        for a in (target(), target(form="classification", valueDomain=ref("labels"),
                                   property=ref("response-mode"), estimand=ref("category"))):
            report = check(a, a)
            self.assertEqual(report["outcome"], "valid-comparison")
            self.assertEqual(report["authority"], "conditional")
            self.assertEqual(report["observation_compatibility"], "not-assessed")
            self.assertCountEqual(report["matches"], ("form", *ROLES))

    def test_one_change_is_enough_even_with_identical_unit(self):
        for role, other in zip(ROLES, ("request", "service-time", "active-time", "cold",
                                       "completed", "submit-last", "successful",
                                       "cancelled", "finite-median"), strict=True):
            with self.subTest(role=role):
                result = check(target(), target(**{role: ref(other)}))
                self.assertEqual(result["outcome"], "invalid-comparison")
                self.assertEqual(result["exclusions"], [role])
        for x, y in (("heat-capacity", "entropy"), ("torque", "energy"),
                     ("item-count", "event-count"), ("ratio", "count")):
            result = check(target(valueDomain=ref(x)), target(valueDomain=ref(y)))
            self.assertEqual(result["exclusions"], ["valueDomain"])

    def test_pin_identity_and_host_semantics(self):
        a = target()
        with self.assertRaisesRegex(DataError, "digest"):
            check(a, target(boundary=ref("other")), pin=digest(encode(a)))
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            check(a, target(boundary=dict(a["boundary"], sha256="0"*64)))
        b = target(boundary=dict(a["boundary"], revision=2))
        self.assertEqual(check(a, b)["exclusions"], ["boundary"])
        self.assertEqual(check(a, b, resolved(a))["outcome"], "unsupported-interpretation")
        moved = target(property=a["object"])
        self.assertEqual(check(moved, moved, resolved(a))["outcome"], "unsupported-interpretation")
        self.assertEqual(check(a, target(form="classification"))["exclusions"], ["form"])

    def test_missing_or_invalid(self):
        a = target(inclusion=dict(status="unknown", reason="selection record lost"))
        self.assertEqual(check(a, a)["outcome"], "insufficient-evidence")
        self.assertEqual(check(a, target(population=ref("all")))["outcome"], "invalid-comparison")
        with self.assertRaises(DataError):
            check(a, target(inclusion={"status": "unknown"}))
        with self.assertRaises(DataError):
            check(a, {k: v for k, v in a.items() if k != "object"})
        with self.assertRaises(UnsupportedOperation):
            check(a, target(form="future"))

    def test_schema_roles(self):
        path = Path(__file__).resolve().parents[1] / "schemas/domain/target.schema.json"
        doc = parse(path.read_bytes())
        self.assertEqual(set(doc["properties"]), set(target()))
        self.assertEqual(set(doc["required"]), set(target()))
        self.assertEqual(doc["properties"]["profile"]["const"], PROFILE)
