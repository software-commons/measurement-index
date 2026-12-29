"""Synthetic balanced sequences with two assignment units and four exposures."""

from commons_engine import digest, encode
from measurement.protocol import ACTUAL, PLAN, PROFILE
from .limits_example import pin


def example():
    stages = [dict(stage=unit + period, unit=unit, period=period, treatment=arm,
                   block="same", conditions="fixed")
              for period, arms in (("early", "AB"), ("late", "BA"))
              for unit, arm in zip(("first", "second"), arms)]
    plan = dict(stages=stages, **{key: pin(key) for key in PLAN})
    events = [dict(row, source=pin(row["stage"])) for row in stages]
    actual = dict(events=events, **{key: pin(key) for key in ACTUAL})
    return dict(profile=PROFILE, plan=plan, plan_digest=digest(encode(plan)), actual=actual)
