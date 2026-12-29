"""Conditional, directional assessments across two fully pinned histories."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .history import trace
from .method import check_ref, consistent_pins
from .proxy import binding as review_key, DECISIONS

PROFILE = "measurement/historical-reuse/1"
CORE = ("subject", "method", "implementation", "instrument", "calibration", "protocol",
        "clock", "enrollment", "input-task", "workload", "population", "environment",
        "judgments", "exclusions", "bounds", "missingness", "allocation", "analysis")


def _endpoint(raw, binding, path, pins):
    fields(binding, ("history", "state", "observation"), path)
    trace(raw, binding["history"])
    history = parse(raw)
    # Check the union, including non-selected ancestors and other branches.
    def remember(kind, ref):
        key = kind, ref["id"], ref["revision"]
        require(pins.setdefault(key, ref["sha256"]) == ref["sha256"],
                path, "conflicting identity across histories")

    for kind in ("subject", "clock"):
        remember(kind, history[kind])
    for item in history["states"]:
        for kind in ("revision", "observation", "population", "method",
                     "actor", "transition", "reconciliation"):
            if kind in item:
                remember(kind, item[kind])
        for ref in item.get("interventions", ()):
            remember("intervention", ref)
    check_ref(binding["observation"], path)
    key = name(binding["state"], path)
    require(key in (history["baseline"], history["end"]), path, "expected selected endpoint")
    state = next(row for row in history["states"] if row["id"] == key)
    require(state["observation"] == binding["observation"], path, "observation mismatch")
    return {"subject": history["subject"], "clock": history["clock"],
            "method": state["method"], "population": state["population"]}


def assess(raw, expected_digest, left_bytes, right_bytes, rule_bytes, *, understood):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected assessment digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown historical profile")
    fields(doc, ("profile", "left", "right", "operation", "use", "rule", "dimensions"), "")
    pins = {}
    left = _endpoint(left_bytes, doc["left"], "/left", pins)
    right = _endpoint(right_bytes, doc["right"], "/right", pins)
    check_ref(doc["rule"], "/rule")
    rule = parse(rule_bytes)
    fields(rule, ("id", "revision", "operation", "use", "dimensions"), "/rule")
    require(type(rule["revision"]) is int, "/rule/revision", "expected integer")
    require(doc["rule"] == dict(id=rule["id"], revision=rule["revision"],
                                sha256=digest(encode(rule))), "/rule", "wrong rule")
    for k in ("operation", "use"):
        require(name(doc[k], "/" + k) == rule[k], "/" + k, "rule scope mismatch")
    require(type(understood) in (set, frozenset) and all(type(k) is str for k in understood),
            "/capabilities", "expected resolved capabilities")
    dims = doc["dimensions"]
    require(type(dims) is dict and set(CORE) <= dims.keys(), "/dimensions", "incomplete inventory")
    if len(dims) > 4096:
        raise UnsupportedOperation("/dimensions: dimension limit")
    fields(rule["dimensions"], sorted(dims), "/rule/dimensions")
    matched, bridges, differences, gaps, unsupported = [], [], [], [], []
    budget = 65536
    references = []
    for key in sorted(dims):
        path = pointer("/dimensions", name(key, "/dimensions"))
        row = dims[key]
        require(type(row) is dict and "status" in row, path, "missing decision")
        status = name(row["status"], path)
        policy = rule["dimensions"][key]
        fields(policy, ("meaning", "required", "requires"), path)
        require(type(policy["required"]) is bool, path, "invalid relevance")
        keys = ("status", "reason")
        extra = {"equal": ("evidence",), "irrelevant": ("evidence",),
                 "bridged": ("evidence", "bridge", "uncertainty"),
                 "different": ("evidence",), "unresolved": ()}
        if status not in extra:
            raise UnsupportedOperation(f"{path}: unknown disposition")
        fields(row, (*keys, *extra[status]), path)
        name(row["reason"], path)
        for ref in ("evidence", "bridge", "uncertainty"):
            if ref in row:
                check_ref(row[ref], pointer(path, ref))
                references.append(row[ref])
        if status == "equal" and key in left:
            require(left[key] == right[key], path, "changed pin requires explicit assessment")
        require(policy["required"] == (status != "irrelevant"), path, "relevance mismatch")
        needed = policy["requires"]
        require(type(needed) is list, path, "expected exclusion prerequisites")
        budget -= len(needed)
        if budget < 0:
            raise UnsupportedOperation("/dimensions: prerequisite limit")
        for k in needed:
            require(name(k, path) in dims and k != key, path, "invalid prerequisite")
        require(len(set(needed)) == len(needed), path, "duplicate prerequisite")
        if name(policy["meaning"], path) not in understood:
            unsupported.append(key)
        elif status == "unresolved":
            gaps.append(key)
        elif status == "different":
            differences.append(key)
        elif status == "bridged":
            bridges.append(key)
        elif status == "equal":
            matched.append(key)
    consistent_pins(references)
    require(any(p["required"] for p in rule["dimensions"].values()),
            "/rule/dimensions", "no comparison conditions")
    for policy in rule["dimensions"].values():
        require(all(rule["dimensions"][k]["required"] for k in policy["requires"]),
                "/rule/dimensions", "irrelevant prerequisite")
    established = set(matched + bridges)
    exclusions = [key for key in differences
                  if established.issuperset(rule["dimensions"][key]["requires"])]
    if unsupported:
        outcome = "unsupported-interpretation"
    elif exclusions:
        outcome = "invalid-comparison"
    elif gaps or differences:
        outcome = "insufficient-evidence"
    else:
        outcome = "valid-comparison"
    return dict(assessment=pin, operation=doc["operation"], use=doc["use"],
                left=doc["left"], right=doc["right"], rule=doc["rule"],
                authority="conditional", evidence_status="unverified", outcome=outcome,
                matches=matched, bridges=bridges, differences=differences, exclusions=exclusions,
                gaps=gaps, unsupported=unsupported,
                irrelevant=sorted(k for k in dims if dims[k]["status"] == "irrelevant"))


def review(raw, expected_digest, left_bytes, right_bytes, rule_bytes, *, understood, decisions):
    """Gate reported dimension decisions on external warrants for this ordered request."""
    result = assess(raw, expected_digest, left_bytes, right_bytes, rule_bytes, understood=understood)
    doc, rule = parse(raw), parse(rule_bytes)
    require(type(decisions) is dict, "", "expected host decisions")
    keys = {"/rule": review_key(expected_digest, "/rule", doc["rule"])}
    paths = {}
    for key in sorted(doc["dimensions"]):
        row = doc["dimensions"][key]
        paths[key] = []
        for role in ("evidence", "bridge", "uncertainty"):
            if role in row:
                path = pointer(pointer("/dimensions", key), role)
                paths[key].append(path)
                keys[path] = review_key(expected_digest, path, row[role])
    states = {path: decisions.get(k, "unresolved") for path, k in keys.items()}
    require(all(state in DECISIONS for state in states.values()), "", "unknown warrant state")
    supported = {k for k, group in paths.items()
                 if group and all(states[p] == "supported" for p in group)}
    established = supported.intersection(result["matches"] + result["bridges"])
    authorized = states["/rule"] == "supported"
    decisive = [k for k in result["exclusions"] if authorized and k in supported
                and established.issuperset(rule["dimensions"][k]["requires"])]
    if result["unsupported"]:
        outcome = "unsupported-interpretation"
    elif decisive:
        outcome = "invalid-comparison"
    elif "unsupported" in states.values():
        outcome = "unsupported-interpretation"
    elif not authorized or len(supported) != len(paths) or result["differences"]:
        outcome = "insufficient-evidence"
    else:
        outcome = "valid-comparison"
    return dict(assessment=expected_digest, authority="conditional", outcome=outcome,
                bindings=keys, dispositions=states, exclusions=decisive,
                unwarranted=sorted(paths.keys() - supported), inspection=result)
