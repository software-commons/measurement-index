"""Trace and coverage checks with explicit synthetic host boundaries."""

from copy import deepcopy

from commons_engine import DataError, Engine, UnsupportedOperation, digest, encode

from .common_example import example
from .series import reviewed_replay

OPS = dict(E="explain", C="coverage")
REQUESTS = "fc2af3f939563a9b5ccf794da12dd433703f69c55bcfaf1a91a7699dceabc4bf"
RESULTS = "97630480a763d9d1bf2967796d999740d353ff542df73fbd668249d8d137edd9"
ORACLE = "2fc54b2b413a88d20d729e50b80459eed28eb6e4f6e991aa3b99fa731ef751ab"


def fingerprint(value):
    return digest(encode(value))


def request(k):
    doc = example()
    case = dict(documents=[doc], host={}, action="describe")
    if k.startswith("E"):
        case.update(action="run", operation="check", arguments=dict(id="a", minimum=2))
        if k in ("E2", "E3"):
            case["arguments"]["id"] = "d" if k == "E2" else "b"
        elif k == "E4":
            case.update(operation="fields", arguments=dict(left="d", right="a"))
        elif k == "E5":
            case["arguments"]["minimum"] = True
        elif k == "E6":
            case.update(operation="rank", arguments={})
        elif k == "E8":
            earlier = dict(doc["rules"]["operations"]["check"], explanation="Earlier rule.")
            case["host"]["expected"] = fingerprint(earlier)
    elif k == "C2":
        doc["coverage"]["scope"] = "Local diamond"
        doc["coverage"]["limitations"].append("No remote records")
    elif k == "C3":
        del doc["rules"]["operations"]["check"]
        doc["requires"].remove("rule")
        doc["coverage"]["exclusions"]["rule"] = "No standalone test"
    elif k == "C4":
        del doc["coverage"]
    elif k == "C5":
        doc["coverage"]["limitations"] = doc["coverage"]["limitations"][0]
    elif k == "C6":
        doc["contract"] = "software-commons/2.0"
    elif k == "C8":
        variant = deepcopy(doc)
        variant["coverage"]["scope"] = "Local diamond"
        case["documents"].append(variant)
    if k in ("E7", "C7"):
        pin = fingerprint(dict(synthetic_receipt_for=fingerprint(doc)))
        case["host"].update(cached=pin, current=[], withdrawn=[pin])
    return case


def gate(case):
    # Only the isolated checks requested by these synthetic scenarios.
    host = case["host"]
    if "cached" in host:
        if host["cached"] in host["withdrawn"]:
            return "withdrawn"
        if host["cached"] not in host["current"]:
            return "no-current-grant"
    docs = case["documents"]
    if len(docs) != 1:
        versions = {(d["dataset"], d["edition"]) for d in docs}
        if len(versions) == 1 and len({fingerprint(d) for d in docs}) > 1:
            return "conflicting-edition"
        return "selection-required"
    if "expected" in host:
        rule = docs[0]["rules"]["operations"][case["operation"]]
        if fingerprint(rule) != host["expected"]:
            return "stale-rule"


def execute(k, case):
    denial = gate(case)
    if denial:
        return dict(phase="host", denial=denial)
    doc, = case["documents"]
    phase = "open"
    try:
        engine = Engine(doc, sha256=fingerprint(doc))
        phase = case["action"]
        if phase == "describe":
            return dict(phase=phase, result=engine.describe())
        return dict(phase=phase, result=engine.run(case["operation"], **case["arguments"]))
    except UnsupportedOperation as err:
        return dict(phase=phase, error="unsupported", reason=str(err))
    except DataError as err:
        return dict(phase=phase, error="invalid", reason=str(err))


def ordered(k, case, actual):
    if k != "E4":
        return True
    rule = case["documents"][0]["rules"]["operations"][case["operation"]]
    return list(actual["result"]["value"]) == rule["fields"]


def report():
    return reviewed_replay("trace", ORACLE, OPS, request, execute, REQUESTS, RESULTS,
                           fingerprint, additional=ordered)
