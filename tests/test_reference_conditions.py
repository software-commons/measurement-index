from copy import deepcopy
from functools import partial
import unittest

from commons_engine import DataError
from research.reference_conditions import assess as project, fingerprints, rules


class ReferenceDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bindings = rules()

    def test_inventory(self):
        self.assertEqual(fingerprints(self.bindings),
                         "d63464e27c5c1d553ba1e4162b3d991df02a2665a45ebdbd37bc7344c8e920fa")

    def test_design_axes(self):
        for name, binding in self.bindings.items():
            assess = partial(project, expected_digest=binding["sha256"])
            binding = binding["rule"]
            axes = binding["conditions"]
            known = {item["meaning"] for item in axes.values()}
            agreed = dict.fromkeys(axes, "agreed")
            self.assertEqual(assess(binding, agreed, understood=known)["outcome"], "valid-comparison")
            for key, axis in axes.items():
                with self.subTest(name=name, key=key):
                    differences = agreed | {key: "different"}
                    report = assess(binding, differences, understood=known)
                    self.assertEqual(report["exclusions"], [key])
                    self.assertEqual(report["outcome"], "invalid-comparison")
                    unknown = known - {axis["meaning"]}
                    self.assertEqual(assess(binding, differences, understood=unknown)["outcome"],
                                     "unsupported-interpretation")
                    gap = agreed | {key: dict(status="ambiguous", reason="unresolved pair")}
                    unresolved = assess(binding, gap, understood=known)
                    self.assertEqual(unresolved["outcome"], "insufficient-evidence")
                    self.assertNotIn(key, unresolved["matches"])
                    with self.assertRaises(ValueError):
                        assess(binding, agreed | {key: "failed"}, understood=known)
                    with self.assertRaises(DataError):
                        assess(binding, {k: v for k, v in agreed.items() if k != key}, understood=known)
            first, second = list(axes)[:2]
            mixed = agreed | {first: "different", second: dict(status="unknown", reason="gap")}
            self.assertEqual(assess(binding, mixed, understood=known)["outcome"], "invalid-comparison")
            limited = known - {axes[second]["meaning"]}
            self.assertEqual(assess(binding, mixed, understood=limited)["outcome"],
                             "unsupported-interpretation")
            weaker = deepcopy(binding)
            del weaker["conditions"][first]
            with self.assertRaises(DataError):
                assess(weaker, {k: v for k, v in agreed.items() if k != first}, understood=known)
