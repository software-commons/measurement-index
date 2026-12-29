"""Assess traceability for the material inputs of a single result."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import parse_rational
from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .proxy import binding, DECISIONS

PROFILE = "measurement/calibration/1"
SCOPE = ("result", "application", "time_basis", "inventory", "dependence")
LINK = ("instrument", "conditions", "validity", "standard_relation", "result_relation",
        "contribution", "resolution", "drift", "correction", "residual")
USE = ("uncertainty_budget", "fitness", "control_plan", "observed_controls",
       "confounding")


def _status(states):
    if "unsupported" in states:
        return "unsupported-interpretation"
    if "excluded" in states:
        return "excluded"
    if "conflicting" in states or "unresolved" in states:
        return "insufficient-evidence"
    return "conditionally-applicable"


def assess(raw, expected_digest, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected calibration digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown calibration profile")
    fields(doc, ("profile", "inputs", "links", "references", *SCOPE, *USE), "")
    require(type(decisions) is dict, "", "expected host decisions")
    refs = {"/" + k: doc[k] for k in SCOPE + USE}
    gaps, expired = [], {}
    inputs, links, roots = doc["inputs"], doc["links"], doc["references"]
    for key in ("inputs", "links", "references"):
        table = doc[key]
        require(type(table) is dict, "/" + key, "expected object")
        if len(table) > 256:
            raise UnsupportedOperation("/" + key + ": table limit")
        for label in sorted(table):
            name(label, "/" + key)
    require(inputs, "/inputs", "expected a material input")
    require(links.keys().isdisjoint(roots), "/links", "ambiguous terminal")
    for key in sorted(roots):
        refs[pointer("/references", key)] = roots[key]

    # Each dependent use identifies its own time on the same pinned scale.
    uses = []
    for key in sorted(inputs):
        uses.append((inputs[key], pointer("/inputs", key)))
    intervals = {}
    for key in sorted(links):
        item = links[key]
        path = pointer("/links", key)
        fields(item, ("start", "end", "parents", *LINK), path)
        refs.update({pointer(path, k): item[k] for k in LINK})
        start, end = parse_rational(item["start"]), parse_rational(item["end"])
        require(start < end, path, "empty validity interval")
        parents = item["parents"]
        require(type(parents) is dict and parents, path, "expected calibration inputs")
        if len(parents) > 256:
            raise UnsupportedOperation(path + ": parent limit")
        intervals[key] = start, end
        for role in sorted(parents):
            loc = pointer(path + "/parents", name(role, path))
            uses.append((parents[role], loc))
            if len(uses) > 4096:
                raise UnsupportedOperation("/links: use limit")
    targets = set()
    for use, path in uses:
        fields(use, ("source", "time", "value"), path)
        refs[path + "/value"] = use["value"]
        source = name(use["source"], path)
        time = parse_rational(use["time"])
        targets.add(source)
        if source in links:
            start, end = intervals[source]
            if not start <= time < end:
                base = pointer("/links", source)
                expired[path] = ["/result", "/application", "/inventory", "/time_basis",
                                 path + "/value", base + "/instrument", base + "/conditions",
                                 base + "/validity"]
        elif source not in roots:
            gaps.append(path)

    # Resolve leaves first. Reject cycles even when another path is missing.
    edges = {}
    for key in sorted(links):
        edges[key] = {v["source"] for v in links[key]["parents"].values()
                      if v["source"] in links}
    while edges:
        ready = {k for k, dependencies in edges.items() if not dependencies}
        require(ready, "/links", "cyclic calibration")
        for key in ready:
            del edges[key]
        for dependencies in edges.values():
            dependencies.difference_update(ready)
    require((links.keys() | roots.keys()) <= targets, "", "unused calibration record")

    keys, states = {}, {}
    for path, ref in refs.items():
        if ref is None:
            states[path] = "unresolved"
            continue
        check_ref(ref, path)
        keys[path] = binding(pin, path, ref)
        state = decisions.get(keys[path], "unresolved")
        require(state in DECISIONS, path, "unexpected decision")
        states[path] = state
    consistent_pins([ref for ref in refs.values() if ref is not None])
    use_paths = {"/" + k for k in USE}
    trace = [state for path, state in states.items() if path not in use_paths]
    if gaps:
        trace.append("unresolved")
    decisive = [path for path, premises in expired.items()
                if all(states[key] == "supported" for key in premises)]
    if decisive:
        trace.append("excluded")
    return dict(request=pin, authority="conditional", bindings=keys,
                dispositions=states, missing=gaps, outside_interval=list(expired),
                interval_premises=expired, decisive_intervals=decisive,
                traceability=_status(trace), use=_status(trace + [states[k] for k in use_paths]))
