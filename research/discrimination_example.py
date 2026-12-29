"""Synthetic mean contrast for conditional interpretation tests."""

from measurement.discrimination import PINS, PROFILE
from .limits_example import pin, q, endpoint


def band(a, b, closed=True):
    return dict(kind="interval", lower=endpoint(a, closed), upper=endpoint(b, closed))


def example():
    def arm(side, n):
        return dict(source=pin(side), mean=q(n), floor_share=q(0), ceiling_share=q(0))

    return dict(profile=PROFILE, scope={k: pin(k) for k in PINS},
                range=band(0, 100), resolution=q(1), resolution_kind="uniform-step",
                target_change=q(5),
                origin="prospective", left=arm("left", 52), right=arm("right", 50),
                margins=band(-5, 5, False),
                analysis=dict(source=pin("analysis"), interval=band(1, 3),
                              confidence=dict(numerator="9", denominator="10"),
                              alpha=dict(numerator="1", denominator="20")))
