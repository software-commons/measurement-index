"""Bind challenge and discovery decisions to independently reviewed premises."""

from hashlib import sha256

from .check_eligibility import DISCOVERY_ONLY
from .ledger import rows
from .packet import encode, identifier

PENDING = frozenset(("search/process", "search/governance"))
GROUPS = {
    "gap": ("challenges", "witness consequence", ("challenge-review.md",)),
    "search": ("searches", "followup disposition",
               ("search-review.md", "aggregation-referral.md")),
}
PINS = {
    "gap": "1f4fec6d6d139f610564608f3dae1db2a7023f4f65554bc9a2f6bee38039c74d",
    "search": "8cf3bdb4301a3ad929fa7f779f270e58eb639b065b2d7385dfa1f87259f1d6d1",
}


def _digest(path):
    if path.resolve() != path.absolute():
        raise ValueError("ambiguous research input")
    return sha256(path.read_bytes()).hexdigest()


def _links(row, ledger):
    # Each supported or retired link must already be part of a checked
    # subject. Its search-specific purpose may differ from the subject use.
    def identity(item):
        return tuple(item[k] for k in ("kind", "id", "revision"))

    def record(item):
        return identity(item) + tuple(item[k] for k in ("sha256", "evidence", "verification"))

    checked = {record(link) for k in row["premises"] for link in ledger[k].get("claim_links", [])}
    seen, restricted = set(), []
    for link in row.get("claim_links", []):
        key = identity(link)
        if key in seen:
            raise ValueError("duplicate discovery link")
        seen.add(key)
        if key in DISCOVERY_ONLY:
            restricted.append(key)
        elif record(link) not in checked:
            raise ValueError("unreviewed discovery link")
    return restricted


def snapshot(group, root, ledger):
    stem, columns, attachments = GROUPS[group]
    decisions = root / "decisions"
    table = stem + ".psv"
    files = {name: _digest(decisions / name) for name in (table, *attachments)}
    expected = {k for k in ledger if k.startswith(group + "/")}
    items = {}
    for entry in rows(decisions, table, "row subjects " + columns):
        k = entry["row"]
        if k not in expected or k in items or None in entry:
            raise ValueError("unexpected or duplicate assignment")
        row = ledger[k]
        subjects = entry["subjects"].split()
        if subjects != row["premises"] or not subjects or len(set(subjects)) != len(subjects):
            raise ValueError("incorrect assignment scope")
        if row["review"] != "open":
            raise ValueError("assignment already decided")
        if group == "search":
            if len(row.get("query_mentions", [])) != 1:
                raise ValueError("missing or ambiguous query log")
            for name in entry["followup"].split():
                path = "discovery/" + identifier(name) + ".md"
                files[path] = _digest(root / path)
        if k in PENDING:
            items[k] = dict(question=row, pending=True)
            continue
        parents = {}
        for subject in subjects:
            parent = ledger[subject]
            if parent["review"] != "closed-within-scope" or not parent.get("basis"):
                raise ValueError("unverified research premise " + subject)
            parents[subject] = parent["basis"]
        items[k] = dict(question=row, parents=parents, discovery_only=_links(row, ledger))
    if set(items) != expected:
        raise ValueError("incomplete assignment inventory")
    return dict(group=group, files=files, items=items)


def apply_reviews(root, ledger):
    updates = {}
    for group in GROUPS:
        packet = snapshot(group, root, ledger)
        pin = sha256(encode(packet)).hexdigest()
        if pin != PINS[group]:
            raise ValueError("changed review basis for " + group)
        for k, item in packet["items"].items():
            if item.get("pending"):
                continue
            result = dict(item["question"], review="closed-within-scope", basis=pin,
                          discovery_only=item["discovery_only"])
            del result["blocker"]
            updates[k] = result
    ledger.update(updates)
