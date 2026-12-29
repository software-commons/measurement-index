import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.discrimination import assess, binding, PREMISES, PINS
from research.discrimination_example import band, example
from research.limits_example import pin, q


def decisions(doc, **changes):
    request = digest(encode(doc))
    return {binding(request, key): changes.get(key, "supported") for key in PREMISES}


def check(doc, approvals=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=decisions(doc) if approvals is None else approvals)


class Discrimination(unittest.TestCase):
    def test_small_nonzero_contrast(self):
        d = example()
        r = check(d)
        self.assertEqual(r["inference"], "equivalent-within-margins")
        self.assertIs(r["observed_tie"], False)
        self.assertEqual(r["difference"], q(2))
        self.assertNotIn("significant", r)
        d["left"], d["right"] = d["right"], d["left"]
        d["analysis"]["interval"] = band(-3, -1)
        self.assertEqual(check(d)["difference"], q(-2))

    def test_strict_containment(self):
        for mean, bounds in ((52, (-4, 5)), (52, (-5, 3)), (52, (-9, 9)), (60, (9, 11))):
            d = example()
            d["left"]["mean"] = q(mean)
            d["analysis"]["interval"] = band(*bounds)
            r = check(d)
            self.assertEqual(r["outcome"], "insufficient-evidence")
            self.assertEqual(r["inference"], "inconclusive")
            self.assertEqual(r["criterion"], "not-contained")

    def test_saturated_observations(self):
        for value, key in ((100, "ceiling_share"), (0, "floor_share")):
            d = example()
            for side in ("left", "right"):
                d[side].update(mean=q(value), **{key: q(1)})
            d["analysis"] = {"missing": "no supported interval for this design"}
            r = check(d)
            self.assertIs(r["observed_tie"], True)
            self.assertEqual(r["inference"], "inconclusive")
            r = check(d, decisions(d, discrimination="excluded"))
            self.assertIs(r["observed_tie"], True)
            self.assertEqual(r["inference"], "insufficient-sensitivity")
            self.assertNotIn("criterion", r)

    def test_separate_premises(self):
        d = example()
        self.assertNotIn("difference", check(d, {}))
        for key in PREMISES:
            for state in ("excluded", "conflicting", "unresolved", "unsupported"):
                r = check(d, decisions(d, **{key: state}))
                self.assertNotIn("criterion", r)
                if key in ("observations", "compatibility"):
                    self.assertNotIn("observed_tie", r)
                if state == "unsupported":
                    self.assertEqual(r["outcome"], "unsupported-interpretation")
        self.assertEqual(check(d, decisions(d, precision="excluded"))["inference"],
                         "insufficient-sensitivity")
        self.assertEqual(check(d, decisions(d, compatibility="excluded"))["outcome"],
                         "invalid-comparison")

    def test_changed_scope(self):
        d = example()
        old = decisions(d)
        for key in PINS:
            changed = dict(d, scope=dict(d["scope"], **{key: pin("new")}))
            self.assertNotIn("criterion", check(changed, old))
        d["origin"] = "retrospective"
        self.assertNotIn("criterion", check(d, old))
        self.assertEqual(check(d)["origin"], "retrospective")
        d["origin"] = "unknown"
        self.assertEqual(check(d)["outcome"], "insufficient-evidence")

    def test_malformed(self):
        d = example()
        for update in (dict(margins=band(-5, 5)), dict(margins=band(-110, 4, False)),
                       dict(margins=band(0, 5, False)), dict(target_change=q(0)),
                       dict(resolution=q(101)), dict(analysis=dict(d["analysis"], alpha=q(0))),
                       dict(analysis=dict(d["analysis"], confidence=q(1))),
                       dict(analysis=dict(d["analysis"], interval=band(-1, 1))),
                       dict(analysis=dict(d["analysis"], interval=band(1, 3, False))),
                       dict(analysis=dict(d["analysis"], confidence={"numerator": "19",
                                                                   "denominator": "20"})),
                       dict(left=dict(d["left"], ceiling_share=q(1))),
                       dict(left=dict(d["left"], floor_share=q(-1))),
                       dict(left=dict(d["left"], ceiling_share=q(1), floor_share=q(1))),
                       dict(left=dict(d["left"], mean=q(100))),
                       dict(left=dict(d["left"], source=d["right"]["source"])),
                       dict(left=dict(d["left"], source=dict(pin("design"), sha256="a"*64)))):
            with self.assertRaises(DataError, msg=str(update)):
                check(dict(d, **update))
        with self.assertRaises(UnsupportedOperation):
            check(dict(d, profile="unknown"))

    def test_grid_resolution(self):
        d = example()
        nominal = dict(d, resolution_kind="nominal-limit", resolution=q(100))
        result = check(nominal, decisions(nominal, discrimination="excluded"))
        self.assertEqual(result["difference"], q(2))
        self.assertEqual(result["inference"], "insufficient-sensitivity")
        for step in (100, 50, 3):
            with self.assertRaises(DataError):
                check(dict(d, resolution=q(step)))
        # Two possible scores can have a mean between them with no interior mass.
        d.update(resolution=q(100))
        for key, a, b in (("left", "12", "13"), ("right", "1", "1")):
            denom = "25" if key == "left" else "2"
            d[key].update(floor_share=dict(numerator=a, denominator=denom),
                          ceiling_share=dict(numerator=b, denominator=denom))
        self.assertEqual(check(d)["difference"], q(2))
        old = decisions(d)
        d["resolution_kind"] = "nominal-limit"
        self.assertNotIn("criterion", check(d, old))
        d["resolution_kind"] = "variable-grid"
        with self.assertRaises(UnsupportedOperation):
            check(d)

    def test_inclusive_grid_limits_with_interior_mass(self):
        half = {"numerator": "1", "denominator": "2"}
        for mean, key in ((25, "floor_share"), (75, "ceiling_share")):
            d = example()
            d.update(resolution=q(50), analysis={"missing": "no interval"})
            d["left"].update(mean=q(mean), **{key: half})
            self.assertEqual(check(d)["difference"], q(mean - 50))
            d["left"]["mean"] = q(mean + 1)
            with self.assertRaises(DataError):
                check(d)

    def test_mixed_mass(self):
        d = example()
        half = {"numerator": "1", "denominator": "2"}
        d["right"].update(floor_share=half, ceiling_share=half)
        self.assertEqual(check(d)["difference"], q(2))
        d["right"]["ceiling_share"] = q(0)
        with self.assertRaises(DataError):
            check(d)
