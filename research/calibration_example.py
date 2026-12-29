"""Two devices share one transfer standard."""

from fractions import Fraction

from measurement.calibration import PROFILE, LINK, SCOPE, USE
from measurement.exact import render


def q(x):
    return render(Fraction(x))


def ref(key):
    from commons_engine import digest, encode
    return dict(id=key, revision=1, sha256=digest(encode(key)))


def example():
    def use(source, time):
        return dict(source=source, time=q(time), value=ref(source + "-reading"))

    def step(key, parent, start):
        return dict(start=q(start), end=q(start + 10),
                    parents={"standard": use(parent, start)},
                    **{k: ref(key + "-" + k) for k in LINK})

    return dict(profile=PROFILE, inputs={"a": use("left", 11), "b": use("right", 11)},
                links={"left": step("left", "shared", 2),
                       "right": step("right", "shared", 3),
                       "shared": step("shared", "root", 0)},
                references={"root": ref("realization")},
                **{k: ref(k) for k in SCOPE + USE})
