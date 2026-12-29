from fractions import Fraction
from itertools import permutations
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.specialist import (CONTRACT, OPERATIONS, PORT, PREMISES, QUESTIONS,
                                    binding, inspect)
from research.limits_example import pin
from research.specialist_example import example


def approvals(doc):
    keys = [*PREMISES, *("question/" + k for k in QUESTIONS), "assumption/selection"]
    return {binding(digest(encode(doc)), k): "supported" for k in keys}


def check(doc, decisions=None, features=None):
    raw = encode(doc)
    if features is None:
        features = {digest(encode(pin("example-model-language")))}
    return inspect(raw, digest(raw), understood=features,
                   decisions=approvals(doc) if decisions is None else decisions)


class Specialist(unittest.TestCase):
    def test_all_external_families(self):
        for op in OPERATIONS:
            doc = dict(example(), operation=op)
            report = check(doc)
            self.assertEqual(report["descriptor"], doc)
            self.assertEqual(report["interpretation"], "conditional-description")
            self.assertEqual(report["admission"], "inspection-only")
            self.assertEqual(report["computation"], "unsupported-computation")
            self.assertNotIn("value", report)
            for state, expected in (("excluded", "inapplicable"),
                                    ("conflicting", "insufficient-evidence"),
                                    ("unsupported", "unsupported-interpretation")):
                decisions = approvals(doc)
                decisions[binding(report["request"], "applicability")] = state
                self.assertEqual(check(doc, decisions)["interpretation"], expected)
            self.assertEqual(check(doc, {})["interpretation"], "insufficient-evidence")
            self.assertEqual(check(doc, features=set())["interpretation"],
                             "unsupported-interpretation")
            del doc["contract"]["verification"]
            with self.assertRaises(DataError):
                check(doc)

    def test_revision_and_evidence_scope(self):
        doc = example()
        original = approvals(doc)
        for key in original:
            partial = original.copy()
            del partial[key]
            self.assertEqual(check(doc, partial)["interpretation"], "insufficient-evidence")
        doc["contract"]["implementation"] = pin("alternate")
        self.assertEqual(check(doc, original)["interpretation"], "insufficient-evidence")
        doc["assumptions"]["extra"] = doc["assumptions"]["selection"]
        self.assertEqual(check(doc)["interpretation"], "insufficient-evidence")
        doc["features"]["other"] = dict(pin("alternate"), sha256="f"*64)
        with self.assertRaisesRegex(DataError, "conflicting"):
            check(doc)

    def test_no_implicit_assumptions(self):
        for group, keys in QUESTIONS.items():
            for k in keys:
                doc = example()
                del doc["questions"][group][k]
                with self.assertRaises(DataError):
                    check(doc)
            doc = example()
            doc["questions"][group] = {"inapplicable": pin("reason")}
            self.assertNotIn(group, check(doc)["declared_applicable"])
            self.assertEqual(check(doc, {})["interpretation"], "insufficient-evidence")
            doc["questions"][group][keys[0]] = pin("silently-ignored")
            with self.assertRaises(DataError):
                check(doc)

    def test_mixed_decisions(self):
        doc = example()
        host = approvals(doc)
        request = digest(encode(doc))
        host[binding(request, "verification")] = "excluded"
        host[binding(request, "reproduction")] = "conflicting"
        report = check(doc, host)
        self.assertEqual(report["interpretation"], "failed-premise")
        self.assertEqual(report["review"]["reproduction"], "conflicting")
        self.assertEqual(check(doc, host, set())["interpretation"], "unsupported-interpretation")
        host[binding(request, "applicability")] = "excluded"
        report = check(doc, host, set())
        self.assertEqual(report["interpretation"], "inapplicable")
        self.assertEqual(report["missing"], ["model"])
        self.assertEqual(report["computation"], "unsupported-computation")

    def test_inert_signature(self):
        for key in CONTRACT:
            doc = example()
            del doc["contract"][key]
            with self.assertRaises(DataError):
                check(doc)
        for group in ("inputs", "outputs"):
            for key in PORT:
                doc = example()
                del next(iter(doc[group].values()))[key]
                with self.assertRaises(DataError):
                    check(doc)
        doc = example()
        doc["contract"]["implementation"]["entrypoint"] = "ignored"
        with self.assertRaises(DataError):
            check(doc)
        with self.assertRaises(UnsupportedOperation):
            check(dict(example(), operation="future"))

    def test_table_limit(self):
        for n in (63, 64, 65):
            doc = example()
            doc["inputs"] = {str(i): doc["inputs"]["observations"] for i in range(n)}
            if n > 64:
                with self.assertRaises(UnsupportedOperation):
                    check(doc)
            else:
                self.assertEqual(check(doc)["descriptor"], doc)

    def test_ordinal_marginals_do_not_fix_joint_benefit(self):
        # Same two marginal distributions, all possible pairings.
        levels = (0, 1)
        answers = set()
        for other in permutations(levels):
            pairs = list(zip(levels, other))
            answers.add((Fraction(sum(a >= b for a, b in pairs), 2),
                         Fraction(sum(a > b for a, b in pairs), 2)))
        self.assertEqual(answers, {(1, 0), (Fraction(1, 2), Fraction(1, 2))})

    def test_prior_sensitivity(self):
        # Fixed likelihood ratio 3. Two priors reverse the posterior majority.
        def posterior(p):
            return 3*p / (3*p + (1-p))
        self.assertEqual(posterior(Fraction(1, 10)), Fraction(1, 4))
        self.assertEqual(posterior(Fraction(1, 2)), Fraction(3, 4))

    def test_realised_does_not_force_everywhere(self):
        # X always observed, Y binary. Only Y can be missing.
        def missing(x, y):
            return Fraction(1, 2) if x == 0 else Fraction(1 + 2*y, 4)
        # Observed X=0 and Y missing. All completions have the same probability.
        self.assertEqual(missing(0, 0), missing(0, 1))
        # For X=1 the completion matters, refuting the stronger condition.
        self.assertNotEqual(missing(1, 0), missing(1, 1))
