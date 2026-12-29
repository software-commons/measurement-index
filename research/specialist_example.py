"""A synthetic statistical procedure described by reference, with no implementation."""

from measurement.specialist import CONTRACT, PORT, PROFILE, QUESTIONS
from .limits_example import pin


def pins(keys, prefix):
    return {k: pin(prefix + "-" + k) for k in keys}


def example():
    questions = {k: pins(keys, k) for k, keys in QUESTIONS.items()}
    return dict(profile=PROFILE, operation="fit", contract=pins(CONTRACT, "model"),
                inputs={"observations": pins(PORT, "data")},
                outputs={"posterior": pins(PORT, "posterior")},
                assumptions={"selection": pins(("condition", "evidence", "challenge",
                                                "failure"), "selection")},
                questions=questions, features={"model": pin("example-model-language")})
