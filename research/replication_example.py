"""Synthetic comparisons, without scores or scientific warrants."""

from measurement.replication import APPARATUS, PROFILE, ROLES, SCOPE
from .limits_example import pin


def example(mode="independent-replication"):
    left = {k: pin(k) for k in ROLES}
    left["events"] = [pin("first"), pin("second")]
    right = dict(left, execution=pin("another-run"))
    if mode != "computational-replay":
        right.update(events=[pin("third")], inputs=pin("other-inputs"))
    if mode == "independent-replication":
        right["study"] = pin("another-study")
    if mode == "measurement-reproducibility":
        right.update({k: pin("other-" + k) for k in APPARATUS})
    return dict(profile=PROFILE, mode=mode, scope={k: pin(k) for k in SCOPE},
                left=left, right=right)
