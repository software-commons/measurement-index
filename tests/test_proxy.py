import unittest

from commons_engine import DataError, digest, encode
from measurement.proxy import PROFILE, PREMISES, SCOPE, assess


def ref(k):
    return dict(id=k, revision=1, sha256=digest(encode({"id": k})))


def example():
    scope = {k: ref(k) for k in SCOPE}
    return dict(profile=PROFILE, direct=dict(observation=ref("reading"), claim=ref("measured")),
                requested=scope.copy(), validated=scope.copy(),
                claims={k: ref(k+"-claim") for k in PREMISES},
                alternatives={"prior experience": ref("experience"), "task mix": ref("mix")},
                limitations="Only the validated tasks within one follow-up window")


def check(doc, **states):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=states)


def supported(doc):
    # Synthetic decision inputs for exercising mechanics. No scientific qualification.
    return {v: "supported" for v in check(doc)["bindings"].values()}


class Proxy(unittest.TestCase):
    def test_direct_only(self):
        doc = example()
        k = check(doc)["bindings"]["direct"]
        r = check(doc, **{k: "supported"})
        self.assertEqual(r["direct_status"], "supported")
        self.assertEqual(r["outcome"], "insufficient-evidence")
        self.assertIn("relationship", r["gaps"])
        self.assertEqual(r["direct"], doc["direct"])
        self.assertNotIn("value", r)

    def test_challenges(self):
        doc = example()
        states = supported(doc)
        record = check(doc, **states)
        self.assertEqual(record["outcome"], "conditionally-applicable")
        for key, decision, expected in [
            ("contrary-evidence", "conflicting", "insufficient-evidence"),
            ("/alternatives/task mix", "unresolved", "insufficient-evidence"),
            ("relationship", "excluded", "excluded"),
            ("limits", "unsupported", "unsupported-interpretation"),
        ]:
            altered = dict(states)
            altered[record["bindings"][key]] = decision
            self.assertEqual(check(doc, **altered)["outcome"], expected)

    def test_scope(self):
        for key in SCOPE:
            doc = example()
            states = supported(doc)
            doc["requested"][key] = ref("different")
            r = check(doc, **states)
            self.assertEqual(r["outside"], [key])
            self.assertEqual(r["outcome"], "insufficient-evidence")
            self.assertEqual(r["direct_status"], "unresolved" if key in
                             ("indicator", "method", "population", "context") else "supported")

    def test_changes(self):
        doc = example()
        states = supported(doc)
        del doc["alternatives"]["task mix"]
        self.assertEqual(check(doc, **states)["outcome"], "insufficient-evidence")
        doc["claims"]["relationship"] = dict(missing="no validation study")
        r = check(doc, **supported(doc))
        self.assertIn("relationship", r["absent"])
        self.assertEqual(r["outcome"], "insufficient-evidence")

    def test_alias_and_self_approval(self):
        doc = example()
        doc["requested"]["construct"]["sha256"] = doc["requested"]["indicator"]["sha256"]
        with self.assertRaisesRegex(DataError, "distinguish"):
            check(doc)
        doc = example()
        doc["direct"]["observation"]["id"] = "context"
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            check(doc)
        doc = example()
        doc["claims"]["relationship"] = doc["direct"]["claim"]
        with self.assertRaises(DataError):
            check(doc)
        doc = example()
        doc["authority"] = "approved"
        with self.assertRaises(DataError):
            check(doc)
