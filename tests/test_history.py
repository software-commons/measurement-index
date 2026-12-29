from fractions import Fraction
import unittest

from commons_engine import DataError, digest, encode
from measurement.history import PROFILE, trace
from measurement.exact import render


def q(x):
    return render(Fraction(x))


def ref(k):
    return dict(id=k, revision=1, sha256=digest(encode({"ref": k})))


def history():
    states = []
    for key, t, parents in [("a", 0, ""), ("b", 1, "a"), ("c", 2, "b"),
                            ("d", 3, "b"), ("e", 4, "cd")]:
        x = dict(id=key, revision=ref("rev-"+key), at=q(t), observation=ref("obs-"+key),
                 population=ref("pool"), method=ref("method"),
                 parents={k: ref("rev-"+k) for k in parents})
        if parents:
            x.update(transition=ref("event-"+key), start=q(1 if key == "d" else t-1),
                     actor=ref("other" if key == "d" else "original"), role="worker",
                     interventions=[], charges=["charge-"+key])
        if len(parents) > 1:
            x["reconciliation"] = ref("join")
        states.append(x)
    return dict(profile=PROFILE, subject=ref("subject"), clock=ref("clock"),
                states=states, baseline="a", end="e")


def check(doc):
    raw = encode(doc)
    return trace(raw, digest(raw))


class History(unittest.TestCase):
    def test_merged_ancestry(self):
        x = history()
        r = check(x)
        self.assertEqual(r["charges"], ["charge-"+k for k in "bcde"])
        self.assertEqual(r["forks"], {"b": ["c", "d"]})
        self.assertEqual(r["joins"], ["e"])
        self.assertEqual(r["independence"], "unresolved")
        self.assertEqual(r["compatibility"], "unassessed")
        r = check(dict(x, baseline="d"))
        self.assertEqual(r["inherited"], list("abd"))
        self.assertEqual(r["added"], list("ce"))
        self.assertEqual(r["charges"], ["charge-c", "charge-e"])
        self.assertEqual(check(dict(x, baseline="e"))["charges"], [])

    def test_disconnected(self):
        with self.assertRaisesRegex(DataError, "not an ancestor"):
            check(dict(history(), baseline="c", end="d"))
        x = history()
        x["states"][1]["parents"] = {"c": ref("rev-c")}
        with self.assertRaisesRegex(DataError, "forward predecessor"):
            check(x)

    def test_substitution(self):
        for changes in (dict(parents={"a": ref("wrong")}), dict(start=q(-1)),
                        dict(at=q(-1)), dict(id="a"), dict(transition=ref("event-c")),
                        dict(charges=["charge-d"]), dict(charges=["x", "x"]),
                        dict(population=dict(ref("pool"), sha256="0"*64))):
            x = history()
            x["states"][1].update(changes)
            with self.assertRaises(DataError):
                check(x)
        x = history()
        del x["states"][-1]["reconciliation"]
        with self.assertRaises(DataError):
            check(x)

    def test_branch_reordering(self):
        x = history()
        expected = check(x)
        x["states"][2:4] = reversed(x["states"][2:4])
        self.assertEqual(check(x)["charges"], expected["charges"])
        with self.assertRaises(DataError):
            trace(encode(x), expected["history"])
