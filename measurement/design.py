"""Strict reference design agreement given an independently verified pair assessment."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .context import match, validate_rule
from .expression import fields, name, require
from .method import check_ref, consistent_pins

PROFILE = "measurement/reference-design/1"
SIDES = ("left", "right")


def _rule(body, expected):
    require(digest(encode(body)) == expected, "/reference", "different reference body")
    fields(body, ("allocation", "definition", "design", "kind", "prior", "selector", "sha256", "state"),
           "/reference")
    require(body["kind"] == "reference", "/reference", "expected reference")
    require(type(body["definition"]) is str, "/definition", "expected canonical text")
    raw = body["definition"].encode()
    doc = parse(raw)
    require(type(doc) is dict and type(doc.get("id")) is str and raw == encode(doc) and digest(raw) == body["sha256"]
            and body["selector"] == "ref/" + doc["id"], "/definition", "different definition")
    design = body["design"]
    fields(design, ("rule", "sha256"), "/design")
    rule = design["rule"]
    axes = validate_rule(rule)
    use = "strict-design/" + doc["id"] + "/" + body["sha256"]
    require(rule["use"] == use and rule["operation"] == "match-design"
            and digest(encode(rule)) == design["sha256"], "/design", "different design")
    for key, axis in axes.items():
        if axis != dict(meaning=use + "/" + key, relation="same-label", requires=[]):
            raise UnsupportedOperation("outside strict reference design")
    return rule


def assess(reference, assessment, *, expected_body, expected_assessment, understood, resolve):
    """Pins and understood meanings come from the host, never from the assessed subjects."""
    body = parse(reference)
    rule = _rule(body, expected_body)
    data = parse(assessment)
    require(digest(encode(data)) == expected_assessment, "/assessment", "substituted pair assessment")
    fields(data, ("profile", "body", "design", "pair", "evidence", "admission", "findings"), "")
    if name(data["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown pair assessment")
    require(data["body"] == expected_body and data["design"] == body["design"]["sha256"],
            "/body", "different assessment scope")
    fields(data["pair"], SIDES, "/pair")
    fields(data["admission"], (*SIDES, "alignment"), "/admission")
    check_ref(data["evidence"], "/evidence")
    for side in SIDES:
        check_ref(data["pair"][side], "/pair/" + side)
    for side in (*SIDES, "alignment"):
        status = data["admission"][side]
        require(status in ("established", "violation", "unresolved", "unsupported"),
                "/admission/" + side, "unknown method finding")
    consistent_pins([*data["pair"].values(), data["evidence"]])
    fields(data["findings"], sorted(rule["conditions"]), "/findings")
    left, right = {}, {}
    for key, value in data["findings"].items():
        if value == "agreed" or type(value) is dict:
            left[key] = right[key] = value
        elif value == "different":
            left[key], right[key] = "left", "right"
        else:
            require(False, "/findings/" + key, "expected agreement, difference or typed gap")
    request = dict(operation="match-design", use=rule["use"], left=left, right=right)
    report = match(encode(rule), data["design"], encode(request), understood=understood)
    missing = []
    for role, ref in (*data["pair"].items(), ("evidence", data["evidence"])):
        raw = resolve(ref["id"], ref["revision"])
        if raw is None:
            missing.append(role)
        else:
            require(type(raw) is bytes and raw and digest(raw) == ref["sha256"],
                    "/" + role, "different supporting bytes")
    states = set(data["admission"].values())
    outcome = report.pop("outcome")
    if "unsupported" in states or report["unsupported"]:
        outcome = "unsupported-interpretation"
    elif missing:
        outcome = "insufficient-evidence"
    elif "violation" in states or report["exclusions"]:
        outcome = "invalid-comparison"
    elif "unresolved" in states:
        outcome = "insufficient-evidence"
    return dict(profile=PROFILE, assessment=expected_assessment, body=expected_body,
                definition=body["sha256"], pair=data["pair"], evidence=data["evidence"],
                admission=data["admission"], missing=sorted(missing),
                design=report, outcome=outcome, authority="conditional")
