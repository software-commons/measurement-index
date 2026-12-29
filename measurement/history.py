"""Pinned state histories with explicit forks, reconciliation and resource support."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational
from .expression import fields, name, pointer, require
from .method import check_ref

PROFILE = "measurement/history/1"
LIMIT = 4096


def _labels(items, path):
    require(type(items) is list, path, "expected list")
    if len(items) > LIMIT:
        raise UnsupportedOperation(f"{path}: item count")
    labels = {name(k, path) for k in items}
    require(len(labels) == len(items), path, "duplicate item")
    return labels


def _ancestors(parents, target):
    seen, pending = set(), [target]
    while pending:
        key = pending.pop()
        if key not in seen:
            seen.add(key)
            pending.extend(parents[key])
    return seen


def trace(raw, expected_digest):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected history digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown history")
    fields(doc, ("profile", "subject", "clock", "states", "baseline", "end"), "")
    check_ref(doc["subject"], "/subject")
    check_ref(doc["clock"], "/clock")
    states = doc["states"]
    require(type(states) is list and states, "/states", "expected nonempty history")
    if len(states) > LIMIT:
        raise UnsupportedOperation("/states: state count")
    math = Arithmetic()
    by_id, parents, times, children = {}, {}, {}, {}
    pins, assigned, transitions = {}, {}, set()

    def bind(record, kind, path):
        check_ref(record, path)
        identity = kind, record["id"], record["revision"]
        require(pins.setdefault(identity, record["sha256"]) == record["sha256"],
                path, "conflicting reference pin")
        return identity

    budget = 65536
    for i, row in enumerate(states):
        path = pointer("/states", i)
        require(type(row) is dict and "parents" in row, path, "missing parents")
        edges = row["parents"]
        require(type(edges) is dict, path, "expected prior state pins")
        base = ("id", "revision", "at", "parents", "observation", "population", "method")
        extra = ("actor", "role", "transition", "start", "interventions", "charges") if i else ()
        if len(edges) > 1:
            extra += ("reconciliation",)
        fields(row, (*base, *extra), path)
        key = name(row["id"], path)
        require(key not in by_id, path, "duplicate state")
        for label in ("revision", "observation", "population", "method"):
            bind(row[label], label, pointer(path, label))
        at = parse_rational(row["at"])
        require(bool(edges) == bool(i), path, "only first state may be root")
        if i:
            bind(row["actor"], "actor", pointer(path, "actor"))
            event_id = bind(row["transition"], "transition", pointer(path, "transition"))
            require(event_id not in transitions, path, "duplicate transition")
            transitions.add(event_id)
            name(row["role"], path)
            start = parse_rational(row["start"])
            require(math.apply("compare", start, at) <= 0, path, "negative duration")
            if len(edges) > 1:
                bind(row["reconciliation"], "reconciliation", path)
            for prior in sorted(edges):
                require(prior in by_id, path, "unknown or forward predecessor")
                check_ref(edges[prior], pointer(path, prior))
                require(edges[prior] == by_id[prior]["revision"], path, "substituted ancestor")
                require(math.apply("compare", times[prior], start) <= 0,
                        path, "transition precedes inherited state")
                children[prior].append(key)
            charges = _labels(row["charges"], pointer(path, "charges"))
            for token in sorted(charges):
                require(token not in assigned, path, "charge assigned to two transitions")
                assigned[token] = key
            interventions = row["interventions"]
            require(type(interventions) is list, path, "expected interventions")
            budget -= len(edges) + len(charges) + len(interventions)
            if budget < 0:
                raise UnsupportedOperation("/states: relation count")
            for event in interventions:
                bind(event, "intervention", path)
        parents[key], by_id[key], times[key], children[key] = sorted(edges), row, at, []
    baseline, end = (name(doc[k], "/" + k) for k in ("baseline", "end"))
    require(baseline in by_id and end in by_id, "", "unknown endpoint")
    history = _ancestors(parents, end)
    require(baseline in history, "/baseline", "not an ancestor")
    inherited = _ancestors(parents, baseline)
    added = history - inherited
    return dict(history=pin, baseline=baseline, end=end, evidence_status="unverified",
                inherited=[k for k in by_id if k in inherited],
                added=[k for k in by_id if k in added],
                joins=[k for k in by_id if k in history and len(parents[k]) > 1],
                forks={k: v for k, v in children.items() if len(v) > 1},
                charges=sorted(t for t, k in assigned.items() if k in added),
                observations={k: row["observation"] for k, row in by_id.items() if k in history},
                independence="unresolved", compatibility="unassessed")
