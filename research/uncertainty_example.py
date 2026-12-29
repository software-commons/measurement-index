"""Synthetic single-axis budget for a model with unit output variance."""

from commons_engine import digest, encode
from measurement.uncertainty import BASE, INPUT_REFS, PROFILE
from measurement.exact import render
from fractions import Fraction


def example(model):
    ref = model["model_evidence"]
    inputs = {key: dict(unit=unit, estimate=render(Fraction(0)), evaluation="B",
                        **dict.fromkeys(INPUT_REFS, ref)) for key, unit in model["inputs"].items()}
    axis = next(iter(model["outputs"]))
    return dict(profile=PROFILE, model=digest(encode(model)), inputs=inputs,
                output=axis, unit=model["outputs"][axis], standard=render(Fraction(1)),
                expansion=None, coverage=None, **dict.fromkeys(BASE, ref))
