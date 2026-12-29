"""Review series evidence with explicit reductions for the local controls."""
from fractions import Fraction
from pathlib import Path
import sys

from commons_engine import encode

from .branch_assessment import assess as review
from .projection_review import REGISTER, pinned
from .common_assessment import REPLAY

GUARDS = ("order-G1", "order-G2", "order-G3", "order-G8")
SHARES = ("membership-I2", "membership-U2")


def rational(pair):
    return Fraction(int(pair["numerator"]), int(pair["denominator"]))


def reduce_guard(request):
    allowed = request["axes"]["t"]["guard"]["allowed"]
    if (allowed["kind"] != "upper" or allowed["upper"]["included"] is not True or
            rational(allowed["upper"]["value"]) != 2):
        raise ValueError("wrong upper guard")
    decisions = {}
    for name, row in request["alternatives"].items():
        t = row["values"]["t"]
        if t["kind"] == "exact":
            low = high = rational(t["value"])
            closed = True
        elif t["kind"] == "interval":
            low = rational(t["lower"]["value"])
            high = rational(t["upper"]["value"])
            closed = t["lower"]["included"]
            if low >= high:
                raise ValueError("expected nondegenerate interval")
        else:
            raise ValueError("unresolved guard input")
        if not 1 <= low <= high <= 3:
            raise ValueError("outside reduction support")
        decisions[name] = {"t": True if high <= 2 else False if low > 2 or (low == 2 and not closed) else None}
    return decisions


def check_share(request, output, union):
    sets = output["sets"]
    a, b, result, frame = (sets[k] for k in ("A", "B", "R", "universe"))
    first, second, expression = request["sets"]
    roster = sorted(request["opportunities"])
    if (not request["closure"]["closed"] or frame["included"] != roster or
            [expression[k] for k in ("id", "left", "right", "op")] !=
            ["R", "A", "B", "union" if union else "intersection"]):
        raise ValueError("wrong population or operation")
    for source, key in ((first, "A"), (second, "B")):
        if (source["op"] != "predicate" or source["id"] != key or
                sorted(source["included"] + source["excluded"] + source["pending"]) != roster or
                any(sets[key][field] != source[field] for field in ("included", "pending"))):
            raise ValueError("different operand partition")
    if len(a["pending"]) != 1 or b["pending"] or result["pending"] or frame["pending"]:
        raise ValueError("unexpected pending membership")
    seen = set(a["included"])
    other = set(b["included"])
    for completion in (seen, seen | set(a["pending"])):
        members = completion | other if union else completion & other
        if sorted(members) != result["included"] or not members <= set(frame["included"]):
            raise ValueError("unresolved share")
    rate = output["proportions"]["rate"]
    if (rate["numerator"] != "R" or rate["denominator"] != "universe" or
            Fraction(len(members), len(frame["included"])) != rational(rate["value"])):
        raise ValueError("share mismatch")
    return result["included"]


def assess(packet, register, projection):
    restrictions = {
        **{k: {"series-containment": "restrict-guard-to-observed-support"} for k in GUARDS},
        **{k: {"finite-share": "resolved-result-and-universe-only"} for k in SHARES},
        "quantity-R1": {"scalar-additive": "positive-rescaling-algebra-only"},
    }
    result = review("series", packet, register, projection, restrictions,
                    ("series_assessment.py", "series-models.md", "series-context.md"))
    for key in GUARDS:
        control = packet["receipts"][key]
        guards = reduce_guard(control["request"])
        if guards != control["actual"]["guards"]:
            raise ValueError("different guard outcome")
        result["decisions"][key]["bounded"] = guards
    for key in SHARES:
        control = packet["receipts"][key]
        result["decisions"][key]["resolved"] = check_share(control["request"], control["actual"],
                                                           key == "membership-U2")
    amount = packet["receipts"]["quantity-R1"]
    method = amount["request"]["method"]
    program = method["program"]
    x = rational(amount["request"]["inputs"]["x"]["value"])
    d = x + x
    if (program["definitions"]["d"] != {"op": "add", "args": [{"parameter": "x"}]*2} or
            program["result"] != {"op": "add", "args": [{"dependency": "d"}]*2} or
            method["output"] != "amount" or amount["actual"]["role"] != "amount" or
            d + d != rational(amount["actual"]["value"])):
        raise ValueError("different amount derivation")
    return result


if __name__ == "__main__":
    packet, register, projection = map(Path, sys.argv[1:])
    joint = pinned(register, REGISTER)
    report = assess(pinned(packet, joint["reports"]["series"]), joint, pinned(projection, REPLAY))
    sys.stdout.buffer.write(encode(report))
