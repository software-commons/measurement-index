"""Screen proposed premise uses against a pinned SCES registry. No authorization."""

from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
import sys

from .check_eligibility import BUNDLE, edition_report, load_policy, require_editions
from .packet import encode, identifier
from .question import ROOT


def inspect_use(registry, claim, digest):
    """Accept only an exact restatement, including conditions and limitations."""
    if (not isinstance(claim, dict) or claim.get("kind") != "claim"
            or type(claim.get("revision")) is not int or claim["revision"] < 1):
        raise ValueError("invalid claim identity")
    identity = ("claim", identifier(claim.get("id")), claim["revision"])
    if identity not in registry.records or registry.record_digest(identity) != digest:
        raise ValueError("unresolved claim pin")
    if encode(claim) != encode(registry.records[identity]):
        raise ValueError("changed assertion or scope requires separate review")
    registry.check_eligibility(identity, registry.now)
    require_editions(edition_report(registry, [identity]), [identity])
    roots = registry.lineage(identity, claim, registry.now)
    if not roots:
        raise ValueError("missing support lineage")
    return frozenset(roots)


def collisions(lineages):
    """Every pair of uses sharing a support origin or captured bytes."""
    if any(not roots for roots in lineages.values()):
        raise ValueError("missing support lineage")
    return [(a, b, sorted(lineages[a] & lineages[b]))
            for a, b in combinations(sorted(lineages), 2)
            if not lineages[a].isdisjoint(lineages[b])]


def inspect_question(policy, subject):
    from .coverage import coverage
    registry = load_policy(policy).Registry(
        ROOT.parent, BUNDLE, datetime.now(timezone.utc),
        repository="software-commons/measurement-index")
    roots = {}
    for row in coverage()[subject]["claim_links"]:
        if row["evidence"] != "supported":
            continue
        identity = ("claim", row["id"], row["revision"])
        if identity in roots:
            raise ValueError("duplicate premise")
        roots[identity] = inspect_use(registry, registry.records[identity], row["sha256"])
    if not roots:
        raise ValueError("no supported premises")
    return roots, collisions(roots)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("supply a pinned SCES checkout and subject")
    roots, overlaps = inspect_question(Path(sys.argv[1]), sys.argv[2])
    for identity, entries in roots.items():
        print(identity, sorted(entries))
    for a, b, shared in overlaps:
        print("shared support", a, b, shared)
    print(len(roots), "premises,", len(overlaps), "overlaps. No independence decision.")
