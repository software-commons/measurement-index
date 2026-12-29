"""Synthetic shared calibration ancestry and an inclusive upper guard."""

from measurement.conformity import LINK, PINS, PROFILE
from .limits_example import exact, pin, q


def link(key, *inputs):
    return dict(kind="calibration", subject=pin(key), inputs=list(inputs),
                **{k: pin(key + "-" + k) for k in LINK})


def example():
    return dict(profile=PROFILE, scope={k: pin(k) for k in PINS},
                network=[dict(kind="reference", subject=pin("standard")),
                         link("first", 0), link("second", 0), link("result", 1, 2)],
                estimate=exact(98), uncertainty=q(1), ceiling=q(1),
                upper=q(100), guard=q(2), inclusive=True)
