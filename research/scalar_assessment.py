"""Bind scalar role decisions, preserving both static diagnostic locations."""
from pathlib import Path
import sys

from commons_engine import digest, encode

from . import branch_assessment, diagnostic_review
from .projection_review import REGISTER, pinned
from .common_assessment import REPLAY

DIAGNOSTICS = "008bee7ba2e1315e84b6954d26eb72faa062bc381d7f010d9a7f0b243d8631ee"


def reconcile(register, report):
    history = report["historical"]
    if history.keys() != register["discrepancies"].keys() or len(history) != 30:
        raise ValueError("incomplete diagnostic coverage")
    for key, item in history.items():
        old = register["discrepancies"][key]
        if (old != item["previous"] or old["agreement"] != "class-only" or
                old["observed_path"] == old["predicted_path"] or
                item["result"] != "distinct-locations" or old["release_decision"] is not None):
            raise ValueError("diagnostic change " + key)
    if digest(encode(report)) != DIAGNOSTICS:
        raise ValueError("different diagnostic replay")
    return history


def assess(packet, register, projection):
    result = branch_assessment.assess("scalar", packet, register, projection, {},
                                      ("scalar_assessment.py", "diagnostic-review.md",
                                       "diagnostics-independent.md", "scalar-static-review.md"))
    history = reconcile(register, diagnostic_review.report())
    for key, decision in result["decisions"].items():
        if (decision["origin"] == "developer") != (key in history):
            raise ValueError("changed prediction origin")
        decision["diagnostic"] = history.get(key)
    return dict(result, diagnostics=DIAGNOSTICS, nested=digest(encode(packet["nested"])))


if __name__ == "__main__":
    packet, register, projection = map(Path, sys.argv[1:])
    joint = pinned(register, REGISTER)
    report = assess(pinned(packet, joint["reports"]["scalar"]), joint, pinned(projection, REPLAY))
    sys.stdout.buffer.write(encode(report))
