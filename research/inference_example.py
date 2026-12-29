"""Placeholder analysis with separate references for the plan and reported use."""

from measurement.inference import DESIGN, PROFILE, ROLES
from .limits_example import pin


def example():
    required = {k: pin("plan-" + k) for k in DESIGN}
    return dict(profile=PROFILE, analysis=pin("analysis"), required=required,
                used=required.copy(), claims={k: pin("premise-" + k) for k in ROLES})
