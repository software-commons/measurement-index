from itertools import product
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.pareto import assess, binding, PREMISES, SCOPE
from research.discrimination_example import band
from research.limits_example import exact, endpoint, pin
from research.pareto_example import axis, example, row


def decisions(doc, **changes):
    request = digest(encode(doc))
    return {binding(request, k): changes.get(k, "supported") for k in PREMISES}


def check(doc, host=None):
    raw = encode(doc)
    return assess(raw, digest(raw), decisions=decisions(doc) if host is None else host)


def two():
    doc = example()
    del doc["alternatives"]["c"], doc["alternatives"]["d"]
    return doc


class Pareto(unittest.TestCase):
    def test_frontier_and_guard(self):
        d = example()
        r = check(d)
        self.assertEqual(r["frontier"], ["a", "b"])
        self.assertEqual(r["omitted"]["d"]["reason"], "constraint-violation")
        self.assertEqual(r["omitted"]["d"]["failed"], ["delay"])
        self.assertEqual(r["basis"], "complete-eligible-subset")
        self.assertEqual(r["outcome"], "valid-comparison")
        self.assertEqual([p["result"] for p in r["pairs"]],
                         ["trade-off", "left-dominates", "trade-off"])
        self.assertNotIn("delay", r["pairs"][0]["axes"])
        self.assertNotIn("score", r)
        self.assertEqual(r["alternatives"], d["alternatives"])

    def test_enumerate_exact(self):
        d = two()
        for x, y, cost, quality in product((-1, 0, 1), (-1, 0, 1), (1, -1), (1, -1)):
            for key, sign in (("cost", cost), ("quality", quality)):
                d["axes"][key]["preference"] = "minimize" if sign < 0 else "maximize"
            d["alternatives"]["b"] = row("b", 5+x, 8+y, 8)
            a, b = x*cost, y*quality
            if a == b == 0:
                expected = "tie"
            elif a*b < 0:
                expected = "trade-off"
            elif a+b > 0:
                expected = "right-dominates"
            else:
                expected = "left-dominates"
            r = check(d)
            self.assertEqual(r["pairs"][0]["result"], expected)
            self.assertEqual(r["basis"], "entire-roster")
            if expected == "tie":
                self.assertEqual(r["frontier"], ["a", "b"])

    def test_unknown_guard_and_incomplete_roster(self):
        d = example()
        for value in (band(9, 11), {"status": "unavailable", "reason": "missing receipt"}):
            d["alternatives"]["d"]["values"]["delay"] = value
            r = check(d)
            self.assertEqual(r["omitted"]["d"]["unresolved"], ["delay"])
            self.assertEqual(r["outcome"], "insufficient-evidence")
            self.assertEqual(r["basis"], "complete-eligible-subset")
            self.assertEqual(r["frontier"], ["a", "b"])
        d["alternatives"]["a"]["values"]["cost"] = dict(status="unknown", reason="no price")
        r = check(d)
        self.assertEqual(r["omitted"]["a"]["missing"], ["cost"])
        self.assertEqual(r["included"], ["b", "c"])

    def test_ineligible_pair(self):
        d = two()
        d["axes"]["delay"]["guard"]["allowed"]["upper"]["included"] = False
        r = check(d)
        self.assertEqual(r["reason"], "constraint-violation")
        self.assertNotIn("frontier", r)
        d["alternatives"]["a"]["values"]["delay"] = band(8, 12)
        self.assertEqual(check(d)["reason"], "incomplete")

    def test_interval_order(self):
        d = two()
        a = d["alternatives"]["a"]["values"]
        a["cost"] = band(2, 4)
        r = check(d)
        self.assertEqual(r["pairs"][0]["axes"]["cost"], "left-or-equal")
        self.assertEqual(r["frontier"], ["a"])
        a["quality"] = exact(6)
        self.assertNotIn("frontier", check(d))
        a["cost"]["upper"] = endpoint(4, False)
        self.assertEqual(check(d)["frontier"], ["a"])
        a["cost"] = band(3, 5)
        r = check(d)
        self.assertEqual(r["pairs"][0]["result"], "unresolved")
        self.assertNotIn("frontier", r)
        d["alternatives"]["b"]["values"]["cost"] = band(3, 5)
        self.assertEqual(check(d)["pairs"][0]["result"], "unresolved")

    def test_evidence(self):
        d = example()
        host = decisions(d)
        for k in PREMISES:
            for state, status in (("excluded", "invalid-comparison"),
                                  ("unresolved", "insufficient-evidence"),
                                  ("conflicting", "insufficient-evidence"),
                                  ("unsupported", "unsupported-interpretation")):
                r = check(d, decisions(d, **{k: state}))
                self.assertEqual(r["outcome"], status)
                self.assertNotIn("frontier", r)
                self.assertNotIn("guards", r)
        for k in SCOPE:
            changed = dict(d, scope=dict(d["scope"], **{k: pin("later")}))
            self.assertNotIn("frontier", check(changed, host))
        d["axes"]["quality"]["preference"] = "minimize"
        self.assertNotIn("frontier", check(d, host))
        self.assertEqual(check(d)["frontier"], ["b"])

    def test_invalid(self):
        for change in ("alias", "pin", "unused", "missing", "weights", "extra"):
            d = two()
            a, b = d["alternatives"].values()
            if change == "alias":
                b["subject"]["sha256"] = a["subject"]["sha256"]
            if change == "pin":
                a["evidence"] = dict(pin("roster"), sha256="0"*64)
            if change == "unused":
                del d["axes"]["delay"]["guard"]
            if change == "missing":
                del a["values"]["quality"]
            if change == "weights":
                d["axes"]["cost"]["weight"] = 2
            if change == "extra":
                b["values"]["unexpected"] = exact(6)
            with self.assertRaises(DataError):
                check(d)
        d = two()
        d["axes"]["cost"]["preference"] = "infer"
        with self.assertRaises(UnsupportedOperation):
            check(d)

    def test_count_limit(self):
        d = example()
        for size in (63, 64, 65):
            d["alternatives"] = {str(i): row(str(i), i, i, 10) for i in range(size)}
            if size > 64:
                with self.assertRaises(UnsupportedOperation):
                    check(d)
            else:
                r = check(d)
                self.assertEqual(len(r["frontier"]), size)
                self.assertEqual(len(r["pairs"]), size*(size-1)//2)

    def test_axis_limit(self):
        d = two()
        for size in (63, 64, 65):
            d["axes"] = {str(i): axis(str(i), "maximize") for i in range(size)}
            for label, alternative in d["alternatives"].items():
                alternative["values"] = {k: exact(int(label == "a")) for k in d["axes"]}
            if size > 64:
                with self.assertRaises(UnsupportedOperation):
                    check(d)
            else:
                result = check(d)
                self.assertEqual(result["frontier"], ["a"])
                self.assertEqual(len(result["pairs"][0]["axes"]), size)
