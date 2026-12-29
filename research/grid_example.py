"""Synthetic tick record. The pins confer no authority."""

from measurement.grid import PROFILE, PINS
from research.limits_example import pin, q


def example():
    return dict(profile=PROFILE, stage="floor-endpoints", ticks=q(1), step=q(10),
                **{k: pin(k) for k in PINS})
