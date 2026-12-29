"""Recover exact partitions in the bounded paired-design profile."""

from commons_engine import parse

from .matched import ROLES, assess


def reconstruct(raw, expected_digest, *, decisions):
    """Recover reported groupings even when the requested contrast is withheld."""
    comparison = assess(raw, expected_digest, decisions=decisions)
    rows = parse(raw)["rows"]
    groups = {role: {} for role in (*ROLES, "pair")}
    for key in sorted(rows):
        row = rows[key]
        for role, table in groups.items():
            unit = row["pair"] if role == "pair" else row["units"][role]
            table.setdefault(unit, []).append(key)
    # A label shared across candidate replication groups calls for
    # explicit review of dependence. Reuse need not imply correlation.
    shared = {}
    for role, table in groups.items():
        if role == "replication":
            continue
        conflicts = {}
        for unit, members in table.items():
            labels = {rows[k]["units"]["replication"] for k in members}
            if len(labels) > 1:
                conflicts[unit] = sorted(labels)
        if conflicts:
            shared[role] = conflicts
    return dict(comparison=comparison, groups=groups, shared_across_replications=shared,
                authority="conditional", effective_sample_size=None)
