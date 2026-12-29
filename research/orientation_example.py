"""An illustrative interpretation and a half-open consumer band."""

from measurement.orientation import PROFILE, SCOPE
from .limits_example import endpoint, exact, pin


def example():
    return dict(profile=PROFILE, scope={k: pin(k) for k in SCOPE}, shape="increasing",
                anchor=exact(5), support=exact(6),
                band=dict(kind="interval", lower=endpoint(3, True), upper=endpoint(7, False)))
