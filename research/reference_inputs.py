"""Synthetic inputs for the current candidate collection. No scientific authority."""

from fractions import Fraction

from commons_engine import digest, encode
from measurement import judgment, population, sample, units
from .exposure_example import devices, event, q, service, span, subject
from .limits_example import pin


def fingerprints(data):
    return digest(encode(data))


def clock():
    coordinate = dict(kind="time", basis="clock", origin="absolute", dimension={"t": q(1)})
    edge = {"from": "ms", "to": "s", "factor": q(1, 1000), "offset": q(0)}
    return dict(profile=units.PROFILE, edges=[edge], units=dict(ms=coordinate, s=coordinate))


def enrollment(frame, eligible, successes=None, *, pending="", closed=True):
    def predicate(label, ids, gaps=""):
        return dict(id=label, op="predicate", rule=label+"@1", included=list(ids),
                    excluded=sorted(set(frame)-set(ids)-set(gaps)), pending=list(gaps))

    sets = [predicate("eligible", eligible),
            dict(id="included", rule="intersection@1", op="intersection",
                 left="universe", right="eligible")]
    ratios = {}
    if successes is not None:
        sets.append(predicate("success", successes, pending))
        ratios["share"] = dict(numerator="success", denominator="included", estimand="per-eligible")
    return dict(profile=population.PROFILE, frame="frame@1", closure=dict(closed=closed, basis="log@1"),
                opportunities={i: {k: i for k in population.ROLES} for i in frame},
                observations={}, sets=sets, proportions=ratios)


def readings(values, unit="s", probability=None, ids=None):
    axis = "time" if unit == "s" else "money"
    system = dict(profile=units.PROFILE, edges=[], units={unit: dict(
        kind=axis, origin="absolute", basis=unit, dimension={axis: q(1)})})
    if ids is None:
        ids = list("abcd"[:len(values)])
    doc = dict(profile=sample.PROFILE, op="mean", frame=pin("sample"), method=pin("summary"),
               eligible=ids, closed=True, grain="individual", unit=unit, system=fingerprints(system),
               scale="ratio", values={k: q(v) for k, v in zip(ids, values, strict=True) if v is not None})
    if probability is not None:
        doc.update(op="quantile", estimator="inverse-empirical", probability=q(probability))
    return dict(request=doc, system=system)


def panel(codes, use="inspection"):
    labels = ["low", "mid", "high"]
    anchors = ["blocked", "assisted", "independent"] if use == "usability" else [
        "absent", "partial", "complete"]
    manual = dict(profile=judgment.RUBRIC, language="en", use=use, scale="ordinal",
                  categories=labels, anchors=dict(zip(labels, anchors)), resolution="unanimous",
                  operations=["equality", "order"], **{k: pin(use+"-"+k) for k in (
                      "manual", "instructions", "training", "monitoring", "construct",
                      "population", "validity", "administration", "scoring")})

    def side(key, ratings):
        return dict(rubric=fingerprints(manual), observation=pin(key),
                    administration=manual["administration"], population=manual["population"],
                    panel={k: pin(k) for k in "ABC"}, ratings=dict(zip("ABC", ratings)))

    return dict(manual=manual, request=dict(profile=judgment.PROFILE, use=use, operation="equality",
                left=side("target", codes), right=side("control", ["mid"]*3), link=dict(status="same")))


def examples():
    for i, (a, b, unit) in enumerate([(420, 1160, "ms"), (1250, 5750, "s"),
                                      (9, 8, "ms"), (10, 10, "ms"), (5, None, "ms"),
                                      (1, 4, "ms")], 1):
        yield "d"+str(i), dict(system=clock(), start=q(a), end=None if b is None else q(b),
                               censor=q(12) if i == 5 else None, aligned=i != 6, target=unit,
                               suspend="included", pair="task" if i == 2 else "request")
    yield "c1", enrollment("abc", "ac")
    scored = enrollment("xy", "x")
    scored["observations"] = {k: dict(opportunity="x", repeat="first", event="score-zero")
                              for k in ("original", "copy")}
    yield "c2", scored
    yield "c3", enrollment("", "")
    yield "c4", enrollment("ab", "a", closed=False)
    yield "c5", enrollment("a", "b")
    yield "p1", enrollment("abcd", "abcd", "ac")
    yield "p2", enrollment("xyz", "xyz", "y")
    yield "p3", enrollment("", "", "")
    yield "p4", enrollment("ab", "a", "b")
    yield "p5", enrollment("ab", "ab", "a", pending="b")
    yield "e1", dict(service(), window=span(0, 4), exposure=q(4),
                     subjects={"A": subject((0, 2), (1, 4))},
                     events=[event(str(i), "A", i) for i in range(3)])
    yield "e2", dict(devices(), window=span(0, 2), exposure=q(7, 2),
                     subjects={"A": subject((0, 2)), "B": subject((0, Fraction(3, 2)))},
                     events=[event(i, i, 1) for i in "AB"])
    yield "e3", dict(service(), subjects={"A": subject((0, 2))}, exposure=q(2),
                     events=[event("edge", "A", 2)])
    yield "e4", dict(service(), subjects={}, events=[], exposure=q(0))
    yield "e5", dict(service(), capture_gap="lost records")
    yield "m1", readings([1, 1, 9])
    yield "m2", readings([1, 4], "cent")
    yield "m3", readings([])
    yield "m4", readings([1, None])
    yield "m5", readings([1, 1], ids=["a", "a"])
    yield "q1", readings([9, 3, 3, 1], probability=Fraction(3, 4))
    for i, p in enumerate([Fraction(1, 3), 0, 1], 2):
        yield "q"+str(i), readings([7, 4, 6], "cent", p)
    yield "q5", readings([], probability=Fraction(1, 2))
    yield "q6", readings([1, None], probability=0)
    yield "q7", readings([1], probability=2)
    yield "j1", panel(["mid"]*3, "usability")
    yield "j2", panel(["low"]*3)
    yield "j3", panel(["low", "high"])
    yield "j4", panel(["mid", "mid"])
    yield "j5", panel(["mid", "other", "mid"])
