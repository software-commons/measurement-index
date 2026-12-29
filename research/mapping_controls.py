"""Finite label and rank controls. All links and authorization are synthetic."""

from hashlib import sha256

from commons_engine import DataError, UnsupportedOperation, encode, parse
from measurement import judgment, scales
from .ledger import ROOT
from .limits_example import pin
from .scope_probe import fingerprint, probe, verified
from .series import replay

OPS = dict(L="lookup", O="ordinal-map")
REQUESTS = "c2dee949981936b0921fc7411f0aeb83d378b0a26369da485b8d326f97258847"
BASE = ["measurement/scales.py", "measurement/exact.py", "measurement/units.py",
        "measurement/expression.py", "docs/scales.md", "schemas/domain/scale-change.schema.json",
        "schemas/domain/rational.schema.json"]
PANELS = BASE + ["measurement/judgment.py", "measurement/method.py", "docs/judgment.md",
                 "schemas/domain/judgment.schema.json", "schemas/domain/rubric.schema.json"]
FILES = dict(L=BASE, O=PANELS)
ORACLE = "555585cb5256a874ebb22d3de7ee70463bf00b75259f8d6c2fb94db719181cfc"


def declaration(k):
    source, target = (["Red", "red"], ["low", "high"]) if k.startswith("L") else (
        list("914"), ["first", "middle", "last"] if k == "O2" else list("zam"))
    table = dict(zip(source, target))
    if k == "L5":
        source.append("Red")
    if k == "L8":
        table["red"] = "low"
    if k == "O3":
        table = dict(zip(source, reversed(target)))
    if k == "O5":
        del table["1"]
    return dict(profile="measurement/scale-change/99" if k.endswith("6") else scales.PROFILE,
                source=source, target=target, map=table, scale="nominal" if k.startswith("L") else "ordinal")


def rubric(codes, form):
    return dict(profile=judgment.RUBRIC, language="en", use="synthetic", scale="ordinal",
                categories=codes, anchors=dict(zip(codes, ["absent", "partial", "complete"])),
                resolution="unanimous", operations=["order"],
                **{key: pin(key) for key in ("population", "administration", "construct")},
                **{key: pin(form + "-" + key) for key in
                   ("manual", "instructions", "training", "monitoring", "validity", "scoring")})


def panel(form, record, one, two):
    return dict(rubric=fingerprint(record), observation=pin("obs-" + form),
                administration=record["administration"], population=record["population"],
                panel=dict(one=pin("one"), two=pin("two")), ratings=dict(one=one, two=two))


def request(k):
    table = declaration(k)
    target = fingerprint(table)
    case = dict(target=target, records={} if k == "L4" else {target: table})
    if k.startswith("L"):
        case["label"] = {"L2": "red", "L3": "RED"}.get(k, "Red")
    if k in ("O4", "O8"):
        left, right = rubric(table["source"], "left"), rubric(table["target"], "right")
        two = dict(status="unobserved", reason="absent") if k == "O4" else "1"
        body = dict(profile=judgment.PROFILE, operation="order", use="synthetic",
                    left=panel("left", left, "9", two), right=panel("right", right, "a", "a"),
                    link=dict(status="mapped", mapping=target, warrant=pin("warrant"),
                              uncertainty=pin("uncertainty")))
        case.update(left=left, right=right, body=body)
    return case


def link_key():
    table = declaration("O1")
    return fingerprint(dict(profile=judgment.PROFILE, use="synthetic", operation="order",
                            left=fingerprint(rubric(list("914"), "left")),
                            right=fingerprint(rubric(list("zam"), "right")),
                            link=dict(status="mapped", mapping=fingerprint(table),
                                      warrant=pin("warrant"), uncertainty=pin("uncertainty"))))


def find(raw):
    case = parse(raw)
    target = case["target"]
    if target not in case["records"]:
        return dict(stage="host", status="insufficient-evidence", absent=target)
    return scales.lookup(encode(case["records"][target]), target, case["label"])


def ordinal(raw):
    case = parse(raw)
    target = case["target"]
    return scales.recoding(encode(case["records"][target]), target)


def contract(f):
    return dict(operation=OPS[f], files=FILES[f], profile=scales.PROFILE,
                output="mapped-label" if f == "L" else "order-preservation")


def execute(k, case):
    f = k[0]
    evaluate = find if f == "L" else ordinal
    if k.endswith("7"):
        return probe(contract(f), case, request(f + "2"), evaluate)
    try:
        if "body" in case:
            return judgment.compare(encode(case["body"]), fingerprint(case["body"]),
                                    encode(case["left"]), encode(case["right"]),
                                    mapping_bytes=encode(case["records"][case["target"]]),
                                    supported_links={link_key()})
        return evaluate(encode(case))
    except (DataError, UnsupportedOperation) as error:
        return dict(error=type(error).__name__, detail=str(error))


ERRORS = {
    "L3": "/label: unknown source label",
    "L5": "/source: duplicate label",
    "L6": "/profile: unfamiliar scale profile",
    "L8": "/map: inadmissible recoding",
    "O5": "/map: expected exactly 1, 4, 9",
    "O6": "/profile: unfamiliar scale profile",
}


def expected(k, case):
    if k in ERRORS:
        return dict(error="UnsupportedOperation" if k.endswith("6") else "DataError", detail=ERRORS[k])
    if k == "L4":
        return dict(stage="host", status="insufficient-evidence", absent=fingerprint(declaration("L1")))
    lookup = k.startswith("L")
    recoding = dict(change=case["target"], authority="conditional", domain="finite",
                    scale="nominal" if lookup else "ordinal", checked=2 if lookup else 3,
                    admissible=k != "O3", reasons=["order-changed"] if k == "O3" else [])
    if lookup:
        return dict(recoding, label="red" if k == "L2" else "Red", value="high" if k == "L2" else "low")
    if k not in ("O4", "O8"):
        return recoding
    gaps = dict(two=dict(status="unobserved", reason="absent")) if k == "O4" else {}
    left = dict(observation=pin("obs-left"), gaps=gaps, mismatches=[], conflict=k == "O8",
                ratings=dict(one="9") if k == "O4" else dict(one="9", two="1"))
    right = dict(observation=pin("obs-right"), gaps={}, mismatches=[], conflict=False,
                 ratings=dict(one="a", two="a"), category="a")
    return dict(request=fingerprint(case["body"]), operation="order", use="synthetic",
                authority="conditional", evidence_status="unverified", left=left, right=right,
                mapping=recoding, link_binding=link_key(), outcome="insufficient-evidence",
                reason="unresolved link or ratings")


def request_pins():
    raw = (ROOT / "mapping-requests.psv").read_bytes()
    if sha256(raw).hexdigest() != REQUESTS:
        raise ValueError("changed mapping request pins")
    header, *lines = raw.decode("ascii").splitlines()
    pins = dict(line.split("|") for line in lines)
    if (header != "id|sha256" or len(lines) != len(pins)
            or set(pins) != {f + str(i) for f in OPS for i in range(1, 9)}):
        raise ValueError("invalid mapping request pins")
    return pins


def matches(k, case, actual, pins=None):
    if pins is None:
        pins = request_pins()
    if fingerprint(case) != pins[k]:
        return False
    if k.endswith("7"):
        if fingerprint(actual["replacement"]) != pins[k[0] + "2"]:
            return False
        if not verified(contract(k[0]), case, request(k[0] + "2"), actual):
            return False
        actual = actual["calculation"]
    return encode(actual) == encode(expected(k, case))


def report():
    pins = request_pins()
    cases = {k: request(k) for k in pins}
    if any(fingerprint(case) != pins[k] for k, case in cases.items()):
        raise ValueError("changed mapping request")
    return replay("mapping", ORACLE, OPS, cases.__getitem__, execute,
                  lambda k, case, actual: matches(k, case, actual, pins))
