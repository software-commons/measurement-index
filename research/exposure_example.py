"""Synthetic reference exercises with coordinates aligned before enrollment."""

from fractions import Fraction

from measurement.exact import render
from measurement.exposure import PROFILE, PINS
from .limits_example import pin


def q(n, d=1):
    return render(Fraction(n, d))


def span(start, end):
    return dict(start=q(start), end=q(end))


def subject(*pairs):
    return dict(intervals=[span(*pair) for pair in pairs], gap=None)


def event(key, who, time):
    return dict(id=key, subject=who, time=q(time))


def service():
    times = [0, 1, Fraction(3, 2), 2, Fraction(5, 2), Fraction(11, 4)]
    return dict(profile=PROFILE, basis={k: pin("service-" + k) for k in PINS},
                window=span(0, 3), subjects={"service": subject((0, 2), (1, 3))},
                events=[event(str(i), "service", t) for i, t in enumerate(times)],
                exposure=q(3), frame_gap=None, capture_gap=None)


def devices():
    return dict(profile=PROFILE, basis={k: pin("device-" + k) for k in PINS},
                window=span(0, 1), exposure=q(3, 2), frame_gap=None, capture_gap=None,
                subjects={"A": subject((0, 1)), "B": subject((0, Fraction(1, 2)))},
                events=[event("a1", "A", Fraction(5, 24)), event("a2", "A", Fraction(20, 24)),
                        event("b1", "B", Fraction(5, 24))])
