"""Conditional matching of resolved context labels against a pinned rule."""

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse

from .expression import STATES, fields, name, pointer, require

PROFILE = "measurement/context-match/1"


def token(value, path):
    if type(value) is str:
        return name(value, path)
    fields(value, ("status", "reason"), path)
    require(name(value["status"], path) in STATES, path, "unknown state")
    name(value["reason"], path)
    return value


def validate_rule(rule):
    require(type(rule) is dict and "profile" in rule, "", "missing context profile")
    if name(rule["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown context profile")
    fields(rule, ("profile", "operation", "use", "conditions"), "")
    name(rule["operation"], "/operation")
    name(rule["use"], "/use")
    table = rule["conditions"]
    require(type(table) is dict and table, "/conditions", "nonempty conditions required")
    if len(table) > 4096:
        raise UnsupportedOperation("/conditions: condition-count")
    edges = 0
    for key in sorted(table):
        path = pointer("/conditions", name(key, "/conditions"))
        item = table[key]
        fields(item, ("meaning", "relation", "requires"), path)
        name(item["meaning"], path + "/meaning")
        name(item["relation"], path + "/relation")
        required = item["requires"]
        require(type(required) is list, path, "expected list of exclusion prerequisites")
        edges += len(required)
        if edges > 65536:
            raise UnsupportedOperation("/conditions: prerequisite-count")
        for other in required:
            require(name(other, path) in table and other != key, path, "invalid prerequisite")
        require(len(set(required)) == len(required), path, "duplicate prerequisite")
    return table


def match(rule_bytes, expected_digest, request_bytes, *, understood):
    """No caller-provided label or capability grants authority or scientific validity."""
    rule = parse(rule_bytes)
    pin = digest(encode(rule))
    require(pin == expected_digest, "/rule", "substituted context rule")
    table = validate_rule(rule)
    request = parse(request_bytes)
    fields(request, ("operation", "use", "left", "right"), "")
    for key in ("operation", "use"):
        require(request[key] == rule[key], "/" + key, "outside requested rule")
    for side in ("left", "right"):
        fields(request[side], sorted(table), "/" + side)
        for key in sorted(table):
            token(request[side][key], pointer("/" + side, key))
    require(type(understood) in (set, frozenset) and all(type(v) is str for v in understood),
            "/capabilities", "expected host-resolved meaning set")
    report = {"rule": pin, "request": digest(encode(request)), "authority": "conditional",
              "operation": rule["operation"], "use": rule["use"], "gaps": [],
              "matches": [], "differences": [], "exclusions": [], "unsupported": []}
    for key in sorted(table):
        item = table[key]
        left, right = request["left"][key], request["right"][key]
        unresolved = False
        for side, value in (("left", left), ("right", right)):
            if type(value) is dict:
                report["gaps"].append(dict(value, side=side, condition=key))
                unresolved = True
        if item["meaning"] not in understood or item["relation"] != "same-label":
            report["unsupported"].append({"condition": key, "meaning": item["meaning"],
                                          "relation": item["relation"]})
        elif not unresolved:
            report["matches" if left == right else "differences"].append(key)
    matches = set(report["matches"])
    for key in report["differences"]:
        if matches.issuperset(table[key]["requires"]):
            report["exclusions"].append(key)
    if report["unsupported"]:
        outcome = "unsupported-interpretation"
    elif report["exclusions"]:
        outcome = "invalid-comparison"
    elif report["gaps"] or report["differences"]:
        outcome = "insufficient-evidence"
    else:
        outcome = "valid-comparison"
    return dict(report, outcome=outcome)
