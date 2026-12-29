"""Reconstruct a typed calculation and compare two immutable analysis records."""

from datetime import datetime
import re

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins, derive
from .proxy import binding, DECISIONS

PROFILE = "measurement/reanalysis/1"
TIMES = ("registered", "selected", "access", "cutoff", "computed")
ROLES = ("plan", "assumptions", "family", "selection", "dependence", "timeline",
         "provenance", "implementation", "method")


def _time(value, path):
    if value is None:
        return None
    require(type(value) is str and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value),
        path, "expected UTC whole second")
    try:
        datetime.fromisoformat(value)
    except ValueError:
        require(False, path, "invalid calendar time")
    return value


def _relative(value, boundary):
    if None in (value, boundary) or value == boundary:
        return "unknown"
    return "before" if value < boundary else "after"


def _record(raw, expected, method_bytes, system_bytes):
    doc = parse(raw)
    require(digest(encode(doc)) == expected, "", "unexpected analysis digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown analysis profile")
    fields(doc, ("profile", "id", "revision", "purpose", "activity", "times", "refs",
                 "inputs", "calculation"), "")
    identity = dict(id=doc["id"], revision=doc["revision"], sha256=expected)
    check_ref(identity, "/analysis")
    name(doc["purpose"], "/purpose")
    fields(doc["refs"], ROLES, "/refs")
    refs = [identity]
    for role in ROLES:
        ref = doc["refs"][role]
        check_ref(ref, "/refs/" + role)
        refs.append(ref)
    if name(doc["activity"], "/activity") not in ("initial", "additional", "recalculation"):
        raise UnsupportedOperation("unknown analysis activity")
    times = doc["times"]
    fields(times, TIMES, "/times")
    for key in TIMES:
        _time(times[key], "/times/" + key)
    computed = times["computed"]
    require(computed is not None, "/times/computed", "missing computation time")
    require(all(t is None or t <= computed for t in times.values()),
            "/times", "event after computation")
    rows = doc["inputs"]
    require(type(rows) is dict and rows, "/inputs", "expected input map")
    if len(rows) > 4096:
        raise UnsupportedOperation("analysis input limit")
    data, observed, gaps = {}, {}, [k for k in TIMES if times[k] is None]
    for k in sorted(rows):
        path = pointer("/inputs", name(k, "/inputs"))
        row = rows[k]
        fields(row, ("source", "role", "collected", "value"), path)
        source = row["source"]
        check_ref(source, path + "/source")
        refs.append(source)
        stamp = _time(row["collected"], path + "/collected")
        if row["role"] == "observation":
            require(stamp is None or stamp <= (times["cutoff"] or computed),
                    path, "observation after cutoff")
            if stamp is None:
                gaps.append(path + "/collected")
            observed[k] = row
        else:
            require(row["role"] == "parameter" and stamp is None,
                    path, "expected observation or untimed parameter")
        data[k] = row["value"]
    require(observed, "/inputs", "no observations")
    revisions = {}
    for row in observed.values():
        ref = row["source"]
        require(revisions.setdefault(ref["id"], ref["revision"]) == ref["revision"],
                "/inputs", "multiple revisions of one observation")
    result = derive(method_bytes, doc["refs"]["method"]["sha256"], system_bytes, encode(data))
    refs.extend(result["bindings"].values())
    consistent_pins(refs)
    require(doc["calculation"] == digest(encode(result)), "/calculation",
            "replay differs from archived calculation")
    output = digest(encode(dict(analysis=identity, result=result)))
    return doc, refs, observed, dict(analysis=identity, output=output, calculation=result,
                                    purpose=doc["purpose"], activity=doc["activity"], timing_gaps=gaps,
                                    registration=_relative(times["registered"], times["access"]),
                                    selection=_relative(times["selected"], times["access"]))



def compare(previous, current, *, decisions):
    """Each bundle is (record bytes, expected digest, method bytes, unit system bytes)."""
    old, a, before, first = _record(*previous)
    new, b, after, second = _record(*current)
    consistent_pins(a + b)
    require(first["analysis"] != second["analysis"], "", "expected a distinct analysis")
    start = old["times"]["computed"]
    require(start <= new["times"]["computed"], "/times", "reversed analysis order")
    by_ref, aliases = {}, {}
    for doc in (old, new):
        for row in doc["inputs"].values():
            ref = row["source"]
            key = ref["id"], ref["revision"]
            require(aliases.setdefault(ref["sha256"], key) == key,
                    "/inputs", "ambiguous source alias")
            require(by_ref.setdefault(key, row) == row,
                    "/inputs", "changed content for pinned source")
    old_sources = {row["source"]["id"]: row["source"] for row in before.values()}
    def classify(row):
        ref = row["source"]
        if ref["id"] in old_sources:
            return "reused" if ref == old_sources[ref["id"]] else "revised-source"
        order = _relative(row["collected"], start)
        return {"before": "earlier-unlisted", "after": "later-collection",
                "unknown": "unknown"}[order]

    lineage = {k: classify(row) for k, row in after.items()}
    pair = digest(encode(dict(previous=first["output"], current=second["output"])))
    keys = {side + "/" + k: binding(pair, side + "/" + k, record["refs"][k])
            for side, record in (("previous", old), ("current", new)) for k in ROLES}
    require(type(decisions) is dict, "", "expected host decisions")
    states = {k: decisions.get(key, "unresolved") for k, key in keys.items()}
    require(all(state in DECISIONS for state in states.values()), "", "invalid decision")
    if "excluded" in states.values():
        status = "incompatible"
    elif "unsupported" in states.values():
        status = "unsupported-interpretation"
    elif (set(states.values()) != {"supported"} or "unknown" in lineage.values() or
          any(r["timing_gaps"] or "unknown" in (r["registration"], r["selection"]) or
              r["calculation"]["status"] != "known" for r in (first, second))):
        status = "insufficient-evidence"
    else:
        status = "conditional"
    return dict(pair=pair, previous=first, current=second, observations=lineage,
                method_changed=old["refs"]["method"] != new["refs"]["method"],
                formula_changed=first["calculation"]["definition"] != second["calculation"]["definition"],
                inputs_changed=first["calculation"]["inputs"] != second["calculation"]["inputs"],
                recalculated=new["activity"] == "recalculation", bindings=keys, decisions=states, status=status,
                authority="conditional", independence="not-assessed")
