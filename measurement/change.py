"""Conditional two-endpoint change, never a claim of persistence or improvement."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import STATES, fields, name, require
from .history import _ancestors
from .method import check_ref, consistent_pins
from .reuse import assess
from .units import UnitSystem, ZERO

PROFILE = "measurement/endpoint-change/1"


def _reading(doc, path, observation, gaps):
    require(type(doc) is dict, path, "expected reading")
    missing = "status" in doc
    extra = ("status", "reason") if missing else ("value",)
    fields(doc, ("observation", "projection", *extra), path)
    check_ref(doc["projection"], path)
    check_ref(doc["observation"], path)
    require(doc["observation"] == observation, path, "reading from different observation")
    if missing:
        require(name(doc["status"], path) in STATES, path, "invalid state")
        gaps[path] = dict(status=doc["status"], reason=name(doc["reason"], path))
        return None
    return parse_rational(doc["value"])


def change(raw, expected_digest, history_bytes, assessment_bytes, rule_bytes, system_bytes,
           *, understood):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected change digest")
    require(type(doc) is dict and "profile" in doc and "op" in doc, "", "missing header")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unfamiliar change profile")
    op = name(doc["op"], "/op")
    if op not in ("delta", "relative-change", "rate-of-change"):
        raise UnsupportedOperation("/op: unsupported operation")
    base = ("profile", "op", "assessment", "use", "system", "unit",
            "scale", "baseline", "end", "continuity")
    fields(doc, (*base, "exposure") if op == "rate-of-change" else base, "")
    result = assess(assessment_bytes, doc["assessment"], history_bytes, history_bytes,
                    rule_bytes, understood=understood)
    require(result["operation"] == op and name(doc["use"], "/use") == result["use"],
            "/assessment", "wrong operation or purpose")
    history = parse(history_bytes)
    require(result["left"]["state"] == history["baseline"] and
            result["right"]["state"] == history["end"], "/assessment", "wrong direction")
    require(history["baseline"] != history["end"], "/assessment", "expected distinct states")
    rows = {row["id"]: row for row in history["states"]}
    parents = {k: r["parents"] for k, r in rows.items()}
    added = (_ancestors(parents, history["end"]) -
             _ancestors(parents, history["baseline"]))
    shifts = [k for k in rows if k in added and
              any(rows[k][field] != rows[parent][field]
                  for parent in parents[k] for field in ("method", "population"))]
    require(not set(result["irrelevant"]) & {"subject", "population", "method"},
            "/assessment", "required change dimension declared irrelevant")
    gaps = {}
    a = _reading(doc["baseline"], "/baseline", result["left"]["observation"], gaps)
    b = _reading(doc["end"], "/end", result["right"]["observation"], gaps)
    projections = [doc[k]["projection"] for k in ("baseline", "end")]
    # Evidence must agree across the assessment and its consuming request.
    evidence = [*projections]
    for row in parse(assessment_bytes)["dimensions"].values():
        evidence.extend(row[k] for k in ("evidence", "bridge", "uncertainty") if k in row)
    if len({(r["id"], r["revision"]) for r in projections}) == 1:
        require(projections[0] == projections[1], "/end", "conflicting projection")
        if result["left"]["observation"] == result["right"]["observation"]:
            require(doc["baseline"] == doc["end"], "/end", "conflicting repeated reading")
    math = Arithmetic()
    system = UnitSystem(system_bytes, arithmetic=math)
    require(doc["system"] == system.pin, "/system", "unit system mismatch")
    unit = name(doc["unit"], "/unit")
    require(unit in system.units, "/unit", "unknown coordinate unit")
    scale = name(doc["scale"], "/scale")
    if scale not in ("interval", "ratio"):
        raise UnsupportedOperation("/scale: change requires numerical differences")
    require(scale != "ratio" or system.units[unit].origin == "absolute", "/unit",
            "shifted ratio unit")
    require(op != "relative-change" or scale == "ratio", "/scale",
            "relative change requires a meaningful zero")
    continuity = doc["continuity"]
    require(type(continuity) is dict and "status" in continuity, "/continuity", "missing decision")
    status = name(continuity["status"], "/continuity")
    if status not in ("continuous", "bridged", "break", "unresolved"):
        raise UnsupportedOperation("/continuity: unknown decision")
    if status == "unresolved":
        fields(continuity, ("status", "reason"), "/continuity")
        gaps["/continuity"] = name(continuity["reason"], "/continuity")
    else:
        keys = ("evidence", "bridge", "uncertainty") if status == "bridged" else ("evidence",)
        fields(continuity, ("status", *keys), "/continuity")
        for key in keys:
            check_ref(continuity[key], "/continuity")
            evidence.append(continuity[key])
    if shifts and status == "continuous":
        gaps["/continuity"] = "population or method shift requires a bridge"
    units = {"difference": unit} if op != "relative-change" else {}
    if op == "rate-of-change":
        exposure = doc["exposure"]
        fields(exposure, ("unit", "amount", "evidence"), "/exposure")
        check_ref(exposure["evidence"], "/exposure")
        evidence.append(exposure["evidence"])
        denominator = name(exposure["unit"], "/exposure")
        require(denominator in system.units and system.units[denominator].origin == "absolute",
                "/exposure", "unknown or shifted exposure unit")
        amount = parse_rational(exposure["amount"])
        require(amount > ZERO, "/exposure", "nonpositive exposure")
        units["per"] = denominator
    consistent_pins(evidence)
    report = dict(request=pin, assessment=result, operation=op, units=units,
                  direction="end-minus-baseline", shifts=shifts, gaps=gaps, evidence_status="unverified")
    if result["outcome"] == "unsupported-interpretation":
        return dict(report, status="unsupported-interpretation")
    if status == "break" or result["outcome"] == "invalid-comparison":
        return dict(report, status="invalid-comparison")
    if gaps or result["outcome"] != "valid-comparison":
        return dict(report, status="insufficient-evidence")
    if op == "relative-change" and a == ZERO:
        return dict(report, status="undefined", reason="zero baseline")
    value = math.apply("subtract", b, a)
    if op == "relative-change":
        value = math.apply("divide", value, a)
    if op == "rate-of-change":
        value = math.apply("divide", value, amount)
    return dict(report, status="conditional", value=render(value))
