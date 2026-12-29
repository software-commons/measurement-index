import unittest

from commons_engine import DataError, digest, encode
from measurement.judgment import PROFILE, RUBRIC, compare
from measurement.scales import PROFILE as SCALE


def ref(k):
    return dict(id=k, revision=1, sha256=digest(encode({"id": k})))


def rubric(codes=("9", "1", "3")):
    keys = ("manual", "instructions", "training", "monitoring", "construct",
            "population", "validity", "administration", "scoring")
    return dict(profile=RUBRIC, language="en", use="inspection", scale="ordinal",
                categories=list(codes), anchors=dict(zip(codes, ["absent", "partial", "complete"])),
                resolution="unanimous", operations=["equality", "order"],
                **{k: ref(k) for k in keys})


def side(key, code, manual):
    return dict(rubric=digest(encode(manual)), observation=ref(key),
                administration=manual["administration"], population=manual["population"],
                panel={k: ref(k) for k in ("one", "two")}, ratings=dict(one=code, two=code))


class Judgments(unittest.TestCase):
    def setUp(self):
        self.a, self.b = rubric(), rubric()
        self.doc = dict(profile=PROFILE, use="inspection", operation="order",
                        left=side("a", "9", self.a), right=side("b", "1", self.b),
                        link=dict(status="same"))

    def run_case(self, mapping=None, links=frozenset()):
        raw = encode(self.doc)
        return compare(raw, digest(raw), encode(self.a), encode(self.b), mapping_bytes=mapping,
                       supported_links=links)

    def test_order_by_anchors(self):
        self.assertEqual(self.run_case()["relation"], "lower")
        self.doc["operation"] = "equality"
        self.assertEqual(self.run_case()["relation"], "different")
        self.doc["operation"] = "mean"
        self.assertEqual(self.run_case()["outcome"], "invalid-comparison")
        self.doc["operation"] = "estimate"
        self.assertEqual(self.run_case()["outcome"], "unsupported-interpretation")

    def test_panel(self):
        d = self.doc["left"]
        d["ratings"]["two"] = "3"
        r = self.run_case()
        self.assertTrue(r["left"]["conflict"])
        self.assertNotIn("relation", r)
        for missing in ({}, {"two": dict(status="unknown", reason="unclear")}):
            d["ratings"] = dict(one="9", **missing)
            r = self.run_case()
            self.assertEqual(r["outcome"], "insufficient-evidence")
            self.assertIn("two", r["left"]["gaps"])
        d["panel"]["two"] = ref("one")
        with self.assertRaises(DataError):
            self.run_case()

    def test_language(self):
        self.b["language"] = "fr"
        self.doc["right"] = side("b", "1", self.b)
        with self.assertRaises(DataError):
            self.run_case()
        self.doc["link"] = dict(status="unresolved", reason="no adaptation evidence")
        self.assertEqual(self.run_case()["outcome"], "insufficient-evidence")

    def test_mapping(self):
        self.b = rubric(("x", "y", "z"))
        self.doc["right"] = side("b", "y", self.b)
        for target in ("xyz", "zyx"):
            change = encode(dict(profile=SCALE, source=self.a["categories"], scale="ordinal",
                                 target=self.b["categories"], map=dict(zip("913", target))))
            self.doc["link"] = dict(status="mapped", mapping=digest(change), warrant=ref("link"),
                                    uncertainty=ref("budget"))
            if target == "xyz":
                pending = self.run_case(change)
                self.assertNotIn("relation", pending)
                links = {pending["link_binding"]}
                self.assertEqual(self.run_case(change, links)["relation"], "lower")
                self.b["language"] = "fr"
                self.doc["right"] = side("b", "y", self.b)
                self.assertNotIn("relation", self.run_case(change, links))
            else:
                with self.assertRaisesRegex(DataError, "inadmissible"):
                    self.run_case(change)

    def test_scope(self):
        self.doc["right"]["population"] = ref("other")
        self.assertEqual(self.run_case()["outcome"], "insufficient-evidence")
        self.doc["left"]["observation"] = self.doc["right"]["observation"]
        with self.assertRaisesRegex(DataError, "conflicting observation"):
            self.run_case()

    def test_pin_conflict(self):
        self.doc["right"]["panel"]["one"]["sha256"] = "0"*64
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            self.run_case()

    def test_nominal(self):
        self.a = self.b = dict(rubric(), scale="nominal", operations=["equality"])
        self.doc.update(left=side("a", "9", self.a), right=side("b", "1", self.b))
        self.assertEqual(self.run_case()["outcome"], "invalid-comparison")
        self.doc["operation"] = "equality"
        self.assertEqual(self.run_case()["relation"], "different")
