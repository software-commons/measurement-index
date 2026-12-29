"""Development probe. Only unqualified synthetic packages can enter this path."""

from fractions import Fraction

from commons_engine import DataError, Engine, UnsupportedOperation, encode, parse

from .context import match

PROFILE = "synthetic/equal-context/0"
FILE = "measurement/profile.json"


def check(condition, message):
    if not condition:
        raise DataError(message)


def open_fixture(path, pin, references=()):
    check(type(pin) is str, "expected knowledge digest")
    engine, files = Engine.open_product(path, sha256=pin, references=references)
    check(engine.identity["schema"] == PROFILE, "unexpected fixture schema")
    check(set(files) == {FILE}, "expected one profile")
    profile = parse(engine.attachment(FILE, files[FILE]))
    check(type(profile) is dict and set(profile) == {"owner", "id", "kind", "version"},
          "invalid fixture profile")
    check(profile["owner"] == engine.identity["dataset"], "owner mismatch")
    check(engine.describe()["records"] == 1, "expected one fixture definition")
    if profile["version"] != PROFILE:
        raise UnsupportedOperation("unsupported fixture profile")
    ops = engine.describe()["operations"]
    check(ops.get("lookup", {}).get("kind") == "get", "invalid lookup operation")
    if references:
        check(ops.get("unit", {}).get("kind") == "traverse", "invalid traversal")
    result = engine.run("lookup", id=profile["id"])
    check(result["status"] in {"unqualified", "unresolved"} and
          all(ref["status"] == "provisional" for trace in result["trace"]
              for ref in trace["evidence"].values()) and
          result["value"]["id"] == profile["id"],
          "expected an exact synthetic identity")
    return engine, profile, result


def compare(base, extension, requested, observed, *, rule, pin, understood):
    """Compare one nonnegative integer reading with an exact target context."""
    foundation, unit, lookup = open_fixture(*base)
    owner, definition, child = open_fixture(*extension, references=(foundation,))
    check(unit["kind"] == "duration" and definition["kind"] == "summary",
          "incompatible definition roles")
    check(not lookup["value"]["links"], "unexpected unit dependency")
    facts = lookup["value"]["facts"]
    check(set(facts) == {"ticks_per_second"}, "expected duration scale")
    scale = facts["ticks_per_second"]["value"]
    check(type(scale) is int and scale > 0, "invalid scale")
    links = child["value"]["links"]
    check(len(links) == 1 and links[0]["relation"] == "unit" and
          "external" in links[0] and links[0]["id"] == unit["id"], "wrong unit link")
    traversal = owner.run("unit", id=definition["id"])
    check(traversal["status"] == "unqualified" and len(traversal["value"]) == 1 and
          traversal["value"][0]["resolved"] is True, "unresolved unit pin")
    context = child["value"]["facts"]
    check(type(requested) is dict and set(requested) == set(context),
          "expected exact context fields")
    check(type(observed) is int and observed >= 0, "invalid duration")
    report = {"qualification": "synthetic-only", "trace": [lookup, child, traversal],
              "requested": requested.copy(), "ticks": observed}
    def label(value):
        if value is None:
            return {"status": "unknown", "reason": "null fixture label"}
        return value

    request = {"operation": "match-summary", "use": "synthetic-probe",
               "left": {k: label(f["value"]) for k, f in context.items()},
               "right": {k: label(v) for k, v in requested.items()}}
    decision = match(rule, pin, encode(request), understood=understood)
    report["context"] = decision
    if decision["outcome"] != "valid-comparison":
        return dict(report, outcome=decision["outcome"],
                    missing=sorted({gap["condition"] for gap in decision["gaps"]}),
                    differences=decision["differences"])
    value = Fraction(observed, scale)
    return dict(report, outcome="valid-comparison", mode="direct" if scale == 1 else "converted",
                seconds=[value.numerator, value.denominator])
