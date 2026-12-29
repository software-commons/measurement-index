"""Coordinate calculations and non-executable specialist descriptors."""
from collections import Counter
from pathlib import Path
import sys

from commons_engine import encode

from .branch_assessment import assess as review
from .projection_review import REGISTER, pinned
from .common_assessment import REPLAY

SPECIAL = dict(supported="conditional-description", missing="insufficient-evidence",
               conflict="insufficient-evidence", unsupported="unsupported-interpretation",
               counterexample="failed-premise", malformed="DataError")


def check_specialist(op, branch, result):
    expected = SPECIAL[branch]
    if branch == "counterexample" and op == "transcendental":
        expected = "inapplicable"
    if result["interpretation"] != expected or {"value", "result", "outputs"} & result.keys():
        raise ValueError("unexpected specialist interpretation " + op)
    if branch != "malformed" and (result["admission"] != "inspection-only" or
                                  result["computation"] != "unsupported-computation"):
        raise ValueError("unexpected specialist capability " + op)
    return expected


def assess(packet, register, projection):
    restrictions = {
        "op/fit/conflict": {"inference-dominance": "out-of-scope"},
        "op/specialized-test/adverse": {"sensitivity-units": "withheld-original-unavailable"},
        "op/specialized-test/missing": {"inference-overlap": "multilevel-treatment-only"},
    }
    for case in ("baseline", "singular"):
        restrictions["op/covariance/" + case] = {"coordinates-matrix": "validity-only"}
        restrictions["op/propagate/" + case] = {
            "metrological-correlation": "difference-v-only",
            "gum-propagation": "explicit-map-only",
        }
    result = review("coordinate", packet, register, projection, restrictions, ("coordinate_assessment.py", "coordinate-assessment.md"))
    counts = Counter()
    for key, entry in result["decisions"].items():
        op = entry["operation"].removeprefix("op/")
        branch = entry["branch"]
        specialist = packet["dossiers"][op]["family"] == "specialist"
        observed = packet["receipts"][key]["actual"]
        if branch == "unauthorized":
            replay = observed["replay"]
            if (len(observed["visits"]) != 1 or
                    any(replay[b]["admission"] != "withheld" for b in ("crossed", "after"))):
                raise ValueError("unexpected replacement admission")
            if specialist:
                check_specialist(op, "supported", replay["calculation"])
            status = "replacement-withheld"
        elif specialist:
            status = check_specialist(op, branch, observed)
        else:
            status = observed.get("status", observed.get("error"))
            if status != dict(supported="conditional", missing="insufficient", counterexample="DataError",
                              malformed="DataError", unsupported="UnsupportedOperation")[branch]:
                raise ValueError("unexpected coordinate outcome")
        entry["outcome"] = status
        counts[status] += 1
    return dict(result, outcomes=dict(counts))


if __name__ == "__main__":
    packet, register, projection = map(Path, sys.argv[1:])
    joint = pinned(register, REGISTER)
    report = assess(pinned(packet, joint["reports"]["coordinate"]), joint, pinned(projection, REPLAY))
    sys.stdout.buffer.write(encode(report))
