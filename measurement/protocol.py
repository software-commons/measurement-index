"""Check exact planned stages and recorded exposures for a complete protocol."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .proxy import binding, DECISIONS

PROFILE = "measurement/protocol/1"
PLAN = ("question", "population", "eligibility", "exclusions", "assignment",
        "randomization", "blocking", "blinding", "response", "analysis",
        "deviation_policy", "diagnostics", "confirmation_plan")
ACTUAL = ("inventory", "enrollment", "allocation", "masking", "chronology",
          "learning", "carryover", "confounding", "dependence", "deviations",
          "selection", "estimability", "confirmation")
FACTORS = ("unit", "period", "treatment", "block", "conditions")
LIMIT = 4096


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected protocol request")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown protocol")
    fields(doc, ("profile", "plan", "actual", "plan_digest"), "")
    plan, actual = doc["plan"], doc["actual"]
    fields(plan, (*PLAN, "stages"), "/plan")
    fields(actual, (*ACTUAL, "events"), "/actual")
    require(digest(encode(plan)) == doc["plan_digest"], "/plan_digest", "changed plan")
    require(type(decisions) is dict, "", "expected host decisions")
    refs, states, keys = [], {}, {}

    def premise(ref, path):
        if ref is None:
            states[path] = "unresolved"
            return
        check_ref(ref, path)
        refs.append(ref)
        keys[path] = binding(pin, path, ref)
        state = decisions.get(keys[path], "unresolved")
        require(state in DECISIONS, path, "invalid decision")
        states[path] = state

    for k in PLAN:
        premise(plan[k], "/plan/" + k)
    for k in ACTUAL:
        premise(actual[k], "/actual/" + k)
    stages, events = plan["stages"], actual["events"]
    require(type(stages) is list and stages and type(events) is list, "", "expected stage lists")
    if max(len(stages), len(events)) > LIMIT:
        raise UnsupportedOperation("/plan: stage bound")
    planned, recorded, units, treatments = {}, {}, {}, {}
    ids, hashes, gaps = set(), set(), []
    for table, destination, path, event in ((stages, planned, "/plan/stages", False),
                                           (events, recorded, "/actual/events", True)):
        for i, row in enumerate(table):
            loc = pointer(path, i)
            columns = ("stage", *FACTORS)
            fields(row, (*columns, "source") if event else columns, loc)
            stage = name(row["stage"], loc)
            require(stage not in destination, loc, "duplicate stage key")
            destination[stage] = row
            for factor in FACTORS:
                if event and row[factor] is None:
                    gaps.append(pointer(loc, factor))
                else:
                    name(row[factor], pointer(loc, factor))
            if event:
                ref = row["source"]
                premise(ref, loc + "/source")
                if ref is not None:
                    require(ref["id"] not in ids and ref["sha256"] not in hashes,
                            loc, "reused exposure record")
                    ids.add(ref["id"])
                    hashes.add(ref["sha256"])
                if row["unit"] is not None:
                    units.setdefault(row["unit"], []).append(stage)
                if row["treatment"] is not None:
                    treatments.setdefault(row["treatment"], []).append(row["period"])
    consistent_pins(refs)
    missing = sorted(planned.keys() - recorded.keys())
    extra = sorted(recorded.keys() - planned.keys())
    reordered = ([k for k in planned if k in recorded] !=
                 [k for k in recorded if k in planned])
    differences = [[k, f] for k in planned if k in recorded for f in FACTORS
                   if recorded[k][f] is not None and recorded[k][f] != planned[k][f]]
    # Check each difference on its own evidence. A later missing event
    # cannot suppress a warranted exclusion on a different stage.
    sources = {stage: f"/actual/events/{i}/source" for i, stage in enumerate(recorded)}
    reasons = []

    def challenge(stage, issue, *premises):
        required = ["/plan/assignment", "/plan/deviation_policy", "/actual/inventory",
                    *premises]
        reasons.append(dict(stage=stage, issue=issue, requires=required,
                            decisive=all(states[k] == "supported" for k in required)))

    for stage in extra:
        challenge(stage, "extra", sources[stage])
    if reordered:
        challenge(None, "order", "/actual/chronology")
    for stage, factor in differences:
        extra_roles = {"block": ["/plan/blocking"], "period": ["/actual/chronology"]}
        challenge(stage, factor, sources[stage], "/actual/allocation",
                  *extra_roles.get(factor, ()))
    decisive = any(item["decisive"] for item in reasons)
    if decisive or "excluded" in states.values():
        outcome = "excluded"
    elif "unsupported" in states.values():
        outcome = "unsupported-interpretation"
    elif missing or gaps or set(states.values()) != {"supported"}:
        outcome = "insufficient-evidence"
    else:
        outcome = "conditionally-applicable"
    return dict(request=pin, outcome=outcome, authority="conditional", missing=missing,
                extra=extra, reordered=reordered, differences=differences, gaps=gaps,
                bindings=keys, dispositions=states, deviation_decisive=decisive,
                deviation_review=reasons, unit_stages=units, treatment_periods=treatments)
