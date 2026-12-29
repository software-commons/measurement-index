import unittest
from fractions import Fraction

from commons_engine import DataError, digest, encode
from measurement.change import PROFILE, change
from measurement.exact import render
from measurement.history import PROFILE as HISTORY
from measurement.reuse import CORE, PROFILE as REUSE
from measurement.units import PROFILE as UNITS


def q(x):
    return render(Fraction(x))


def ref(x):
    return dict(id=x, revision=1, sha256=digest(encode({"ref": x})))


def unit(k):
    return dict(kind=k, dimension={k: q(1)}, basis="local", origin="absolute")


SYSTEM = encode(dict(profile=UNITS, units={"m": unit("distance"), "s": unit("duration")}, edges=[]))


def example():
    states = []
    for i, k in enumerate("abc"):
        x = dict(id=k, revision=ref(k), observation=ref("obs-"+k), population=ref("same"),
                 method=ref("m"), parents={}, at=q(i))
        if i:
            prior = states[-1]
            x.update(parents={prior["id"]: prior["revision"]}, start=q(i-1),
                     actor=ref("agent"), role="operator", transition=ref("t-"+k),
                     charges=[], interventions=[])
        states.append(x)
    return dict(profile=HISTORY, subject=ref("x"), clock=ref("clock"), states=states,
                baseline="a", end="c")


def run(op="delta", *, h=None, reverse=False, decisions=None, understood=CORE, **extra):
    h = h or example()
    history = encode(h)
    endpoints = [dict(history=digest(history), state=x["id"], observation=x["observation"])
                 for x in (h["states"][0], h["states"][-1])]
    if reverse:
        endpoints.reverse()
    scope = dict(operation=op, use="change")
    rule = encode(dict(**scope, id="rule", revision=1,
                       dimensions={k: dict(meaning=k, required=True, requires=[]) for k in CORE}))
    dims = {k: dict(status="equal", reason="synthetic", evidence=ref("e")) for k in CORE}
    dims.update(decisions or {})
    assessment = encode(dict(**scope, profile=REUSE, left=endpoints[0], right=endpoints[1],
                             dimensions=dims, rule=dict(id="rule", revision=1, sha256=digest(rule))))
    request = dict(profile=PROFILE, op=op, assessment=digest(assessment), use="change",
                   system=digest(SYSTEM), unit="m", scale="ratio",
                   baseline=dict(observation=ref("obs-a"), projection=ref("a"), value=q(4)),
                   end=dict(observation=ref("obs-c"), projection=ref("c"), value=q(1)),
                   continuity=dict(status="continuous", evidence=ref("scope")))
    request.update(extra)
    raw = encode(request)
    return change(raw, digest(raw), history, assessment, rule, SYSTEM, understood=set(understood))


class Change(unittest.TestCase):
    def test_change(self):
        self.assertEqual(run()["value"], q(-3))
        self.assertEqual(run("relative-change")["value"], q("-3/4"))
        for v in (0, -1, 2):
            exposure = dict(amount=q(v), unit="s", evidence=ref("meter"))
            if v <= 0:
                with self.assertRaises(DataError):
                    run("rate-of-change", exposure=exposure)
            else:
                r = run("rate-of-change", exposure=exposure)
                self.assertEqual(r["value"], q("-3/2"))
                self.assertEqual(r["units"], {"difference": "m", "per": "s"})

    def test_zero_and_missing(self):
        zero = dict(observation=ref("obs-a"), projection=ref("a"), value=q(0))
        self.assertEqual(run("relative-change", baseline=zero)["status"], "undefined")
        self.assertEqual(run(baseline=zero)["value"], q(1))
        missing = dict(observation=ref("obs-c"), projection=ref("c"),
                       status="censored", reason="deadline")
        self.assertEqual(run(end=missing)["status"], "insufficient-evidence")
        with self.assertRaises(DataError):
            run("relative-change", scale="interval")

    def test_shift_and_reset(self):
        h = example()
        h["states"][1]["method"] = ref("other")
        result = run(h=h)
        self.assertEqual(result["shifts"], ["b", "c"])
        self.assertNotIn("value", result)
        bridge = dict(status="bridged", evidence=ref("scope"), bridge=ref("map"),
                      uncertainty=ref("mapping-error"))
        self.assertEqual(run(h=h, continuity=bridge)["value"], q(-3))
        self.assertEqual(run(continuity=dict(status="break", evidence=ref("reset")))["status"],
                         "invalid-comparison")

    def test_direction(self):
        with self.assertRaisesRegex(DataError, "direction"):
            run(reverse=True)
        with self.assertRaisesRegex(DataError, "different observation"):
            run(end=dict(observation=ref("obs-a"), projection=ref("c"), value=q(1)))
        self.assertEqual(run(understood=[])["status"], "unsupported-interpretation")
        r = run(decisions={"environment": dict(status="unresolved", reason="missing")})
        self.assertNotIn("value", r)

    def test_repeated_source(self):
        h = example()
        h["states"][-1]["observation"] = ref("obs-a")
        with self.assertRaisesRegex(DataError, "conflicting repeated reading"):
            run(h=h, end=dict(observation=ref("obs-a"), projection=ref("a"), value=q(9)))
