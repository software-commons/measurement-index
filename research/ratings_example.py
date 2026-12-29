"""Fictional categories. Raters have identical strict order and no exact matches."""

from commons_engine import digest, encode

from measurement.judgment import RUBRIC
from measurement.paired_ratings import PROFILE, SCOPE
from .limits_example import pin


def example():
    keys = ("manual", "instructions", "training", "monitoring", "construct",
            "population", "validity", "administration", "scoring")
    rubric = dict(profile=RUBRIC, language="en", use="inspection", scale="ordinal",
                  categories=["z", "b", "a"], anchors={"z": "none", "b": "some", "a": "all"},
                  resolution="unanimous", operations=["order", "equality"],
                  **{k: pin(k) for k in keys})
    identity = digest(encode(rubric))
    rows = [dict(rubric=identity, observation=pin(key), administration=pin("administration"),
                 population=pin("population"), panel={k: pin(k) for k in ("first", "second")},
                 ratings=dict(first=a, second=b))
            for key, a, b in (("item1", "z", "b"), ("item2", "b", "a"))]
    return dict(profile=PROFILE, rubric=identity, rows=rows, **{k: pin(k) for k in SCOPE}), rubric
