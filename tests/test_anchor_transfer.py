import unittest
from itertools import product

from commons_engine import digest, encode
from measurement.judgment import PROFILE, compare
from tests.test_judgment import ref, rubric, side


class AnchorTransfer(unittest.TestCase):
    def assess(self, left, right, form, link, approvals=frozenset()):
        request = encode(dict(profile=PROFILE, use="inspection", operation="order",
                              left=left, right=right, link=link))
        return compare(request, digest(request), encode(rubric()), encode(form),
                       supported_links=approvals)

    def test_complete_roster_and_disagreement(self):
        form = rubric()
        left = side("a", "9", form)
        right = side("b", "1", form)
        left["panel"]["three"] = ref("three")
        for values in product(["9", "1", "3", None], repeat=3):
            left["ratings"] = {k: v for k, v in zip(left["panel"], values) if v}
            result = self.assess(left, right, form, dict(status="same"))
            seen = set(values) - {None}
            self.assertEqual(result["left"]["conflict"], len(seen) > 1)
            self.assertEqual(len(result["left"]["gaps"]), values.count(None))
            if None in values or len(seen) != 1:
                self.assertEqual(result["outcome"], "insufficient-evidence")
                self.assertNotIn("relation", result)
            else:
                self.assertEqual(result["relation"],
                                 {"9": "lower", "1": "equal", "3": "higher"}[values[0]])

    def test_rewording_requires_new_evidence(self):
        left = side("a", "1", rubric())
        form = rubric()
        form["anchors"]["1"] = "complete with assistance"
        right = side("b", "1", form)
        link = dict(status="incompatible", reason="changed task", evidence=ref("finding"))
        pending = self.assess(left, right, form, link)
        self.assertEqual(pending["outcome"], "insufficient-evidence")
        supported = {pending["link_binding"]}
        self.assertEqual(self.assess(left, right, form, link, supported)["outcome"],
                         "invalid-comparison")
        for key in ("manual", "instructions", "training", "monitoring", "scoring"):
            other = dict(form, **{key: ref("updated-" + key)})
            result = self.assess(left, side("b", "1", other), other, link, supported)
            self.assertEqual(result["outcome"], "insufficient-evidence")
            self.assertNotIn("relation", result)
