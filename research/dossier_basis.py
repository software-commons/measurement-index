"""Trace explicit proposal revisions through the complete local evidence graph."""

from .check_eligibility import require_editions
from .review_basis import ReviewBasis


def evidence(family, revisions, eligibility):
    if not revisions or any(type(revision) is not int or revision < 1 for revision in revisions.values()):
        raise ValueError("missing or invalid proposal revisions")
    refs = {n: dict(kind="claim", id=n, revision=rev) for n, rev in sorted(revisions.items())}
    basis = ReviewBasis()
    entries = basis.collect(refs.values())
    required = {(r["kind"], r["id"], r["revision"]) for entry in entries.values()
                if (r := entry["record"])["kind"] == "claim"}
    eligible, editions = eligibility
    if required - set(eligible):
        raise ValueError(f"ineligible {family} premise")
    require_editions(editions, required)
    index = {}
    for name, ref in refs.items():
        location = basis.identity(ref)
        index[name] = dict(record=location, sha256=entries[location]["sha256"],
                           dependencies=sorted(basis.identity(k) for k in basis.edges[location]))
    return dict(index=index, records=entries, artifacts=basis.artifacts(entries),
                editions=[dict(item, claim=list(item["claim"])) for item in editions if item["claim"] in required])
