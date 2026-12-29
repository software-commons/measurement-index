import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.limits import assess, AXES, binding, PINS, PREMISES
from research.limits_example import example, endpoint, exact, missing, pin


def decisions(doc):
    return {binding(digest(encode(doc)), k): "supported" for k in PREMISES}


def check(doc, host=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=decisions(doc) if host is None else host)


class Limits(unittest.TestCase):
    def test_deadline(self):
        doc = example()
        self.assertIs(check(doc)["value"], False)
        doc["support"]["lower"]["included"] = True
        result = check(doc)
        self.assertEqual(result["ambiguity"], "mixed-truth")
        self.assertNotIn("value", result)
        doc["operation"] = "ge"
        self.assertIs(check(doc)["value"], True)
        # Elapsed time on a particular resource is a different target.
        proof = decisions(doc)
        doc["scope"]["quantity"] = pin("charged-time")
        doc["axes"].update(limit="exact", availability="observed")
        doc["support"] = exact(10)
        doc["receipt"] = pin("meter")
        doc["operation"] = "eq"
        self.assertNotIn("value", check(doc, proof))
        self.assertIs(check(doc)["value"], True)

    def test_missing_never_imputed(self):
        doc = missing()
        doc["reference"] = exact(0)
        doc["operation"] = "eq"
        for state in AXES["availability"]:
            if state in ("observed", "bounded"):
                continue
            doc["axes"]["availability"] = state
            result = check(doc)
            self.assertEqual(result["axes"]["availability"], state)
            self.assertNotIn("value", result)
        doc["axes"].update(availability="observed", limit="exact")
        doc.update(support=exact(0), receipt=pin("zero"))
        self.assertIs(check(doc)["value"], True)

    def test_availability_independent(self):
        doc = example()
        for key, label, expected in (("validity", "invalid", "invalid-comparison"),
                                     ("eligibility", "excluded", "invalid-comparison"),
                                     ("eligibility", "inapplicable", "invalid-comparison"),
                                     ("validity", "unresolved", "insufficient-evidence"),
                                     ("eligibility", "unresolved", "insufficient-evidence")):
            changed = dict(doc, axes=dict(doc["axes"], **{key: label}))
            self.assertEqual(check(changed)["outcome"], expected)
            self.assertNotIn("value", check(changed))
        doc["axes"].update(coverage="truncated", occurrence="aborted")
        self.assertNotIn("value", check(doc, {}))
        self.assertIs(check(doc)["value"], False)

    def test_censoring_and_partial(self):
        doc = example()
        doc["axes"]["limit"] = "left-censored"
        doc["support"] = dict(kind="upper", upper=endpoint(10, True))
        self.assertIs(check(doc)["value"], True)
        doc["axes"]["limit"] = "interval-censored"
        doc["support"] = dict(kind="interval", lower=endpoint(8, False), upper=endpoint(12, True))
        self.assertEqual(check(doc)["outcome"], "insufficient-evidence")
        doc.update(operation="in-range", reference=doc["support"].copy())
        self.assertIs(check(doc)["value"], True)
        doc["axes"]["limit"] = "partial"
        doc["reference"]["upper"] = endpoint(12, False)
        self.assertNotIn("value", check(doc))

    def test_review_bound_to_request(self):
        doc = example()
        proof = decisions(doc)
        for key in PINS:
            revised = dict(doc, scope=dict(doc["scope"], **{key: pin("revised")}))
            self.assertNotIn("value", check(revised, proof))
        for key in PREMISES:
            for status, outcome in (("unsupported", "unsupported-interpretation"),
                                    ("excluded", "invalid-comparison"),
                                    ("conflicting", "insufficient-evidence"),
                                    ("unresolved", "insufficient-evidence")):
                changed = proof.copy()
                changed[binding(digest(encode(doc)), key)] = status
                self.assertEqual(check(doc, changed)["outcome"], outcome)
        doc["reference"] = exact(9)
        self.assertNotIn("value", check(doc, proof))

    def test_invalid_and_unsupported(self):
        doc = example()
        for key, value in (("occurrence", "blocked"), ("availability", "unknown"),
                           ("limit", "left-censored"), ("limit", "missing")):
            with self.assertRaises(DataError):
                check(dict(doc, axes=dict(doc["axes"], **{key: value})))
        with self.assertRaises(DataError):
            check(dict(missing(), support=exact(0)))
        with self.assertRaises(DataError):
            check(dict(doc, receipt=dict(pin("clock"), sha256="0"*64)))
        with self.assertRaises(UnsupportedOperation):
            check(dict(doc, operation="impute"))
        del doc["receipt"]
        with self.assertRaises(DataError):
            check(doc)
