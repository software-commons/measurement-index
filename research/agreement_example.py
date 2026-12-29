"""Synthetic common-reference scalar results for an all-pairs check."""

from commons_engine import digest, encode
from measurement.agreement import PINS, PROFILE
from measurement.units import PROFILE as UNITS
from .limits_example import pin, q

SYSTEM = encode(dict(profile=UNITS, edges=[], units={
    "s": dict(kind="time", basis="synthetic", origin="absolute", dimension={"T": q(1)})}))


def example(values=(0, 1, 2)):
    ids = [f"reading-{i}" for i in range(len(values))]
    return dict(profile=PROFILE, system=digest(SYSTEM), factor=q(1),
                basis={key: pin(key) for key in PINS}, axes=dict.fromkeys(ids, "s"),
                values={k: dict(unit="s", value=q(x)) for k, x in zip(ids, values, strict=True)},
                covariance={i: {j: dict(units=["s", "s"], value=q(int(i == j)))
                                for j in ids} for i in ids})
