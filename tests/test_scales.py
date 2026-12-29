import unittest
from itertools import permutations
from fractions import Fraction

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exact import render
from measurement.scales import PROFILE, affine, recoding, lookup


def q(n):
    return render(Fraction(n))


def check(item, fn=recoding):
    raw = encode(item)
    return fn(raw, digest(raw))


def change(kind, a, b, domain="real", **kwargs):
    return dict(profile=PROFILE, scale=kind, factor=q(a), offset=q(b),
                domain=dict(kind=domain, **kwargs))


def finite(kind, order="ABC", **kwargs):
    return dict(profile=PROFILE, scale=kind, source=list("abc"), target=list("ABC"),
                map=dict(zip("abc", order)), **kwargs)


class Changes(unittest.TestCase):
    def test_domain_is_not_sample(self):
        x = change("interval", 1, -1, "positive-set", values=[q(2), q(4)])
        self.assertTrue(check(x, affine)["admissible"])
        x["domain"]["values"].append(q(1))
        self.assertEqual(check(x, affine)["failed_indices"], [2])
        x["domain"] = {"kind": "positive-real"}
        self.assertEqual(check(x, affine)["reasons"], ["positive-domain-violation"])
        self.assertFalse(check(change("ordinal", 1, -1, "positive-real"), affine)["admissible"])
        self.assertTrue(check(change("ordinal", 1, 0, "positive-real"), affine)["admissible"])

    def test_families(self):
        for a, b, valid in [(1, 0, {"ordinal", "interval", "ratio", "absolute"}),
                            (3, 0, {"interval", "ratio", "ordinal"}),
                            (1, -4, {"interval", "ordinal"}), (0, 1, set()), (-2, 0, set())]:
            for scale in ("absolute", "ratio", "interval", "ordinal"):
                self.assertEqual(check(change(scale, a, b), affine)["admissible"], scale in valid)
        for values in ([], [q(-2)], [q(0)], [q(1), q(1)]):
            with self.assertRaises(DataError):
                check(change("interval", 1, 0, "positive-set", values=values), affine)
        with self.assertRaises(UnsupportedOperation):
            check(change("logarithmic", 1, 0), affine)

    def test_finite_recodings(self):
        for scale, count in (("nominal", 6), ("ordinal", 1), ("cyclic", 3)):
            accepted = sum(check(finite(scale, order))["admissible"]
                           for order in permutations("ABC"))
            self.assertEqual(accepted, count)
        self.assertFalse(check(finite("nominal", "AAC"))["admissible"])
        self.assertTrue(check(finite("cyclic", "CAB"))["admissible"])
        self.assertFalse(check(finite("cyclic", "CBA"))["admissible"])
        with self.assertRaises(DataError):
            check(dict(finite("nominal"), map={"a": "A", "b": "B"}))

    def test_partial_isomorphism(self):
        x = finite("partial", "BCA", source_order=[["a", "b"], ["b", "c"]],
                   target_order=[["B", "C"], ["C", "A"], ["B", "A"]])
        self.assertTrue(check(x)["admissible"])
        x["source_order"].pop()
        self.assertEqual(check(x)["reasons"], ["comparability-changed"])
        x["target_order"].append(["A", "B"])
        with self.assertRaisesRegex(DataError, "cyclic strict order"):
            check(x)

    def test_all_three_label_partial_relations(self):
        possible = [("a", "b"), ("b", "c"), ("a", "c")]
        for mask in range(8):
            source = [list(pair) for i, pair in enumerate(possible) if mask & (1 << i)]
            # For this topological order the sole possible indirect relation is a < c.
            expected = mask | 4 if mask & 3 == 3 else mask
            for other in range(8):
                target = [[u.upper(), v.upper()] for i, (u, v) in enumerate(possible)
                          if other & (1 << i)]
                actual = other | 4 if other & 3 == 3 else other
                rule = finite("partial", source_order=source, target_order=target)
                self.assertEqual(check(rule)["admissible"], expected == actual)

    def test_label_limit_and_failure_precedence(self):
        values = [str(i) for i in range(4096)]
        rule = dict(profile=PROFILE, scale="nominal", source=values, target=values,
                    map={k: k for k in values})
        self.assertTrue(check(rule)["admissible"])
        with self.assertRaisesRegex(UnsupportedOperation, "label-count"):
            check(dict(rule, source=values + ["overflow"]))
        with self.assertRaisesRegex(DataError, "duplicate label"):
            check(dict(finite("ordinal"), source=["a", "b", "b"]))
        with self.assertRaisesRegex(DataError, "unknown endpoint"):
            check(finite("partial", source_order=[["a", "d"]], target_order=[]))

    def test_lookup_key_identity(self):
        labels = ["a", "A", "a ", " a", "01", "1", "\u00e9", "e\u0301"]
        targets = [str(i) for i in range(len(labels))]
        raw = encode(dict(profile=PROFILE, scale="nominal", source=labels, target=targets,
                          map=dict(zip(labels, targets))))
        for key, value in zip(labels, targets):
            self.assertEqual(lookup(raw, digest(raw), key)["value"], value)
        for key in ("001", "A ", 1, True):
            with self.assertRaisesRegex(DataError, "/label"):
                lookup(raw, digest(raw), key)
        for duplicate in (b'"a"', b'"\\u0061"'):
            # A last-key-wins decoder would restore exactly the expected document.
            changed = raw.replace(b'"map":{', b'"map":{' + duplicate + b':"1",', 1)
            with self.assertRaisesRegex(DataError, "duplicate JSON field"):
                lookup(changed, digest(raw), "a")

    def test_lookup(self):
        raw = encode(finite("ordinal"))
        self.assertEqual(lookup(raw, digest(raw), "a")["value"], "A")
        with self.assertRaisesRegex(DataError, "unknown source"):
            lookup(raw, digest(raw), "Z")
        with self.assertRaisesRegex(DataError, "unexpected change"):
            lookup(raw, "0"*64, "a")
        bad = encode(finite("ordinal", "BAC"))
        with self.assertRaisesRegex(DataError, "inadmissible"):
            lookup(bad, digest(bad), "a")
