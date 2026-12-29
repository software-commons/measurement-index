"""Local host bridge for the seven shared methods and their strict pair rules."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from . import admission, definition, design, elapsed, finite
from .expression import require

OWNER = "software-commons/measurement-index"
CALCULATE = "calculate-reference"
COMPARE = "compare-reference-design"
METHODS = {**finite.DEFINITIONS, "duration": elapsed.REFERENCE}


def _evaluate(body, operation, raw, expected, *, resolve_claim, resolve_support,
              understood, system):
    """Private calculation only. Caller holds the approved closure and request."""
    packet = parse(raw)
    require(type(packet) is dict and encode(packet) == raw and digest(raw) == expected,
            "/request", "request mismatch")
    selector = body.get("selector")
    require(body.get("kind") == "reference" and type(selector) is str
            and selector.startswith("ref/"), "/selector", "expected shared reference")
    key = selector[4:]
    if key not in METHODS or operation not in (CALCULATE, COMPARE):
        raise UnsupportedOperation("outside shared reader")
    require(body.get("sha256") == METHODS[key] and type(body.get("definition")) is str,
            "/definition", "wrong method")
    reference = body["definition"].encode()
    if operation == COMPARE:
        require(system is None, "/system", "unexpected system")
        evidence = definition.inspect(reference, METHODS[key], owner=OWNER,
                                      namespace="reference", resolve=resolve_claim)
        result = design.assess(encode(body), raw, expected_body=digest(encode(body)),
                               expected_assessment=expected, understood=understood,
                               resolve=resolve_support)
        if evidence["unresolved"]:
            result["unresolved"] = evidence["unresolved"]
            if result["outcome"] != "unsupported-interpretation":
                result["outcome"] = "insufficient-evidence"
        return result
    if key == "duration":
        require(type(system) is bytes and digest(system) == packet.get("system"),
                "/system", "expected exact clock system")
        return elapsed.elapsed(reference, raw, expected, system, resolve_claim=resolve_claim,
                               resolve_support=resolve_support)
    require(system is None, "/system", "unexpected system")
    return finite.evaluate(reference, raw, expected, resolve_claim=resolve_claim,
                           resolve_support=resolve_support)


def read(key, operation, raw, *, refresh, resolve_support, understood=(), system=None):
    """Refresh returns (foundation Input, admission keyword arguments) under host control."""
    if operation not in (CALCULATE, COMPARE):
        raise UnsupportedOperation("unknown reference operation")
    source, options = refresh()
    require(source.owner == OWNER, "/owner", "expected shared foundation")
    start = admission.admit([source], key, operation, raw, **options)
    if start["outcome"] != "admitted":
        return dict(start=start, result=None)
    records = {r["id"]: r["record"] for r in start["inspection"]["dependencies"]}
    specs = [r["body"] for r in records.values() if r["entry"]["kind"] == "specification"]
    require(len(specs) == 1 and type(specs[0].get("evidence")) is dict,
            "/specification", "missing unique evidence source")

    def claim(label, revision):
        path = f"sces/records/claim/{label}--{revision}.json"
        text = specs[0]["evidence"].get(path)
        return None if text is None else text.encode()

    result = _evaluate(records[key]["body"], operation, raw, start["scope"]["inputs"],
                       resolve_claim=claim, resolve_support=resolve_support,
                       understood=frozenset(understood), system=system)
    current, options = refresh()
    end = admission.finish(start, [current], key, operation, raw, **options)
    return dict(start=start, end=end, result=result if end["outcome"] == "admitted" else None)
