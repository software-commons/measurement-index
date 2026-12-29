"""Assemble a reproducible review queue for one investigation. No authority."""

from hashlib import sha256
import sys

from .coverage import coverage
from .ledger import ROOT, SUBJECTS
from .packet import encode, key
from .review_basis import ReviewBasis

CONTROLS = ("charter.md", "boundary.md", "independent-scope.md", "reconciliation.md",
            "search.psv", "ledger.py", "operations.psv", "references.psv")


def questions(subject, ledger):
    """Keep prerequisites, incoming search assignments and challenges distinct."""
    if subject not in SUBJECTS:
        raise ValueError("expected a subject identifier")
    required = {subject}
    pending = [subject]
    while pending:
        for parent in ledger[pending.pop()]["premises"]:
            if parent not in required:
                required.add(parent)
                pending.append(parent)
    linked = {
        k for k, row in ledger.items()
        if k.startswith(("search/", "gap/")) and required.intersection(row["premises"])
    }
    return sorted(required), sorted(linked)


def dossier(subject, root=ROOT):
    ledger = coverage(root)
    required, linked = questions(subject, ledger)
    rows = {k: ledger[k] for k in required + linked}
    refs = {}
    for row in rows.values():
        for link in row.get("claim_links", []):
            ref = key(link)
            refs[ReviewBasis.identity(ref)] = ref
    basis = ReviewBasis(root.parent)
    entries = basis.collect(refs.values())
    for row in rows.values():
        for link in row.get("claim_links", []):
            if entries[basis.identity(link)]["sha256"] != link["sha256"]:
                raise ValueError("claim changed during assembly")
    return dict(subject=subject, scope="inspection-only", required=required,
                related=linked, obligations=rows,
                downstream=sorted(k for k, row in ledger.items()
                                  if subject in row["premises"] and k not in rows),
                controls={name: sha256((root / name).read_bytes()).hexdigest() for name in CONTROLS},
                adoption=sha256((root.parent / "sces/adoption.json").read_bytes()).hexdigest(),
                records={k: v["sha256"] for k, v in entries.items()},
                artifacts=basis.artifacts(entries))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply one research subject")
    sys.stdout.buffer.write(encode(dossier(sys.argv[1])))
