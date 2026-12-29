import unittest

from commons_engine import DataError, digest, encode
from measurement.history import PROFILE as HISTORY
from measurement.reuse import CORE, PROFILE, assess


def ref(k):
    return dict(id=k, revision=1, sha256=digest(encode({"ref": k})))


def snapshot(key):
    row = dict(id=key, parents={}, revision=ref("revision-"+key), population=ref("population"),
               method=ref("method"), observation=ref("obs-"+key),
               at=dict(numerator="0", denominator="1"))
    return dict(profile=HISTORY, states=[row], clock=ref("clock"), subject=ref("subject"),
                baseline=key, end=key)


def binding(x):
    return dict(history=digest(encode(x)), state=x["end"], observation=x["states"][0]["observation"])


def decision(status):
    d = dict(status=status, reason="example")
    if status != "unresolved":
        d.update(evidence=ref("basis"))
    if status == "bridged":
        d.update(bridge=ref("link"), uncertainty=ref("budget"))
    return d


class Reuse(unittest.TestCase):
    def setUp(self):
        self.a, self.b = snapshot("first"), snapshot("second")
        self.policy = dict(id="contrast", revision=1, operation="delta", use="inspection",
                           dimensions={k: dict(required=True, meaning=k, requires=[]) for k in CORE})
        self.doc = dict(profile=PROFILE, operation="delta", use="inspection",
                        dimensions={k: decision("equal") for k in CORE})

    def invoke(self, reverse=False, understood=frozenset(CORE)):
        policy = encode(self.policy)
        rule = dict(id="contrast", revision=1, sha256=digest(policy))
        raw = encode(dict(self.doc, left=binding(self.a), right=binding(self.b), rule=rule))
        a, b = encode(self.a), encode(self.b)
        return assess(raw, digest(raw), b if reverse else a, a if reverse else b, policy,
                      understood=understood)

    def test_evidence(self):
        self.assertEqual(self.invoke()["outcome"], "valid-comparison")
        dims = self.doc["dimensions"]
        dims["instrument"] = decision("unresolved")
        self.assertEqual(self.invoke()["outcome"], "insufficient-evidence")
        dims["population"] = decision("different")
        self.assertEqual(self.invoke()["outcome"], "invalid-comparison")
        self.policy["dimensions"]["population"]["requires"] = ["instrument"]
        self.assertEqual(self.invoke()["outcome"], "insufficient-evidence")
        dims["instrument"] = decision("bridged")
        self.assertEqual(self.invoke()["exclusions"], ["population"])
        self.assertEqual(self.invoke(understood=set())["outcome"], "unsupported-interpretation")

    def test_relevance(self):
        self.doc["dimensions"]["clock"] = decision("irrelevant")
        with self.assertRaises(DataError):
            self.invoke()
        self.policy["dimensions"]["clock"]["required"] = False
        self.assertEqual(self.invoke()["irrelevant"], ["clock"])
        self.policy["dimensions"]["analysis"]["requires"] = ["clock"]
        with self.assertRaises(DataError):
            self.invoke()

    def test_direct_and_converted(self):
        self.b["states"][0]["method"] = ref("new-method")
        with self.assertRaisesRegex(DataError, "changed pin"):
            self.invoke()
        self.doc["dimensions"]["method"] = decision("bridged")
        r = self.invoke()
        self.assertEqual(r["bridges"], ["method"])
        self.assertEqual(r["evidence_status"], "unverified")
        del self.doc["dimensions"]["method"]["uncertainty"]
        with self.assertRaises(DataError):
            self.invoke()

    def test_substitution(self):
        with self.assertRaises(DataError):
            self.invoke(reverse=True)
        self.doc["use"] = "other"
        with self.assertRaises(DataError):
            self.invoke()
        self.doc["use"] = "inspection"
        self.b["states"][0]["population"]["sha256"] = "0"*64
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            self.invoke()

    def test_inventory(self):
        del self.doc["dimensions"]["environment"]
        with self.assertRaises(DataError):
            self.invoke()
