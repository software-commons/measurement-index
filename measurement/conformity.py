"""Assessment against a pinned upper limit with an explicit uncertainty ceiling."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .intervals import Endpoint, Interval, interval, relation
from .method import check_ref, consistent_pins

PROFILE = "measurement/conformity/1"
PINS = ("result", "target", "unit", "conditions", "time", "rule",
        "uncertainty_model", "consequences", "input_inventory")
LINK = ("certificate", "indication_relation", "result_relation", "validity",
        "uncertainty", "correction", "drift")
PREMISES = ("observations", "compatibility", "rule-authority", "rule-scope",
            "uncertainty-budget", "input-coverage", "fitness")
STATES = ("supported", "excluded", "unresolved", "unsupported", "conflicting")


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _pins(row, keys, path):
    for key in keys:
        check_ref(row[key], path + "/" + key)
    return [row[key] for key in keys]


def _network(doc, refs):
    # Dependencies precede their users. Shared references are represented once.
    nodes = doc["network"]
    require(type(nodes) is list and nodes, "/network", "expected nonempty list")
    if len(nodes) > 64:
        raise UnsupportedOperation("/network: node limit")
    roots, depths, identities = set(), {}, set()
    premises = []
    for i, row in enumerate(nodes):
        path = "/network/" + str(i)
        require(type(row) is dict and "kind" in row, path, "missing kind")
        kind = name(row["kind"], path)
        if kind not in ("reference", "calibration"):
            raise UnsupportedOperation(path + ": unknown link kind")
        fixed = ("kind", "subject")
        fields(row, fixed if kind == "reference" else (*fixed, "inputs", *LINK), path)
        refs.extend(_pins(row, ("subject",), path))
        identity = row["subject"]["sha256"]
        require(identity not in identities, path, "duplicate subject")
        identities.add(identity)
        premises.append("node-" + str(i))
        depth = 1
        if kind == "calibration":
            refs.extend(_pins(row, LINK, path))
            parents = row["inputs"]
            require(type(parents) is list and 0 < len(parents) <= i and
                    all(type(p) is int and 0 <= p < i for p in parents) and
                    parents == sorted(set(parents)), path, "expected ordered earlier inputs")
            roots.difference_update(parents)
            depth += max(depths[p] for p in parents)
            if depth > 32:
                raise UnsupportedOperation(path + ": calibration depth")
        roots.add(i)
        depths[i] = depth
    require(roots == {len(nodes) - 1} and nodes[-1]["kind"] == "calibration" and
            nodes[-1]["subject"] == doc["scope"]["result"],
            "/network", "all paths must feed the specified result")
    return premises


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected request digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown conformity profile")
    fields(doc, ("profile", "scope", "network", "estimate", "uncertainty",
                 "ceiling", "upper", "guard", "inclusive"), "")
    fields(doc["scope"], PINS, "/scope")
    refs = _pins(doc["scope"], PINS, "/scope")
    premises = _network(doc, refs)
    consistent_pins(refs)
    math = Arithmetic()
    support = interval(doc["estimate"], "/estimate", math)
    u, ceiling, upper, guard = (parse_rational(doc[k]) for k in
                               ("uncertainty", "ceiling", "upper", "guard"))
    require(all(x.numerator >= 0 for x in (u, ceiling, guard)), "",
            "negative uncertainty, ceiling or guard")
    require(type(doc["inclusive"]) is bool, "/inclusive", "expected boolean")
    limit = math.apply("subtract", upper, guard)
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for key in (*PREMISES, *premises):
        state = decisions.get(binding(pin, key), "unresolved")
        require(state in STATES, key, "invalid host decision")
        review[key] = state
    result = dict(request=pin, review=review, acceptance_limit=render(limit))
    states = set(review.values())
    if "excluded" in states:
        return dict(result, outcome="invalid-comparison")
    if "unsupported" in states:
        return dict(result, outcome="unsupported-interpretation")
    if states != {"supported"}:
        return dict(result, outcome="insufficient-evidence", reason="premises")
    if math.apply("compare", u, ceiling) > 0:
        return dict(result, outcome="insufficient-evidence", reason="uncertainty")
    region = Interval(None, Endpoint(limit, doc["inclusive"]))
    inside = relation("in-range", support, region, math)
    if inside is None:
        return dict(result, outcome="insufficient-evidence", reason="boundary")
    return dict(result, outcome="valid-comparison", rule_met=inside)
