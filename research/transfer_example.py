"""Example of proposed adaptation. Placeholder pins have no evidentiary authority."""

from measurement.transfer import ENDPOINT, PREMISES, PROFILE, PROPOSAL
from .limits_example import pin


def example():
    source = {k: pin("original-" + k) for k in ENDPOINT}
    return dict(profile=PROFILE, source=source,
                destination=dict(source, population=pin("other"), language=pin("translated")),
                proposal={k: pin("argument-" + k) for k in PROPOSAL},
                claims={k: pin("evidence-" + k) for k in PREMISES})
