"""Reconstruct the inputs to a scoped investigation decision. No release authority."""

from hashlib import sha256
from pathlib import Path
import sys

from .check_eligibility import assess, require_editions
from .coverage import coverage
from .packet import encode, key
from .question import CONTROLS, ROOT
from .review_basis import ReviewBasis


REALIZATION_PIN = "d1181d0d1d36aee6b32686d6fb5cdcc69f7e76d3fb502aa24e33ce8e2d8aaf01"
REALIZATION = (
    "research/decisions/01.md",
    "research/decisions/01-review.md", "research/decisions/01-addendum.md",
    "research/discovery/operational-frame.md",
    *(f"research/discovery/{name}.md" for name in (
        "realization", "representation", "scale", "model", "operational", "process",
        "timing", "vocabulary", "vocabulary-comparison")),
    "tests/test_context.py", "tests/test_temporal.py", "tests/test_representation.py",
    "research/representation_example.py", "measurement/context.py", "measurement/exact.py",
    "measurement/temporal.py", "measurement/expression.py", "measurement/scales.py",
    "sces/adoption.json", "AGENTS.md", "docs/governance.md", "research/scope-disposition.md",
)


def capture(subject, inputs, root=ROOT.parent):
    """Preserve all direct assignments and their premise, conflict and receipt history."""
    ledger = coverage(root / "research")
    question = ledger[subject]
    links = question["claim_links"]
    basis = ReviewBasis(root)
    entries = basis.collect(key(link) for link in links)
    controls = [f"research/{name}" for name in CONTROLS]
    files = {}
    for name in (*controls, *inputs):
        item = root / name
        if item.resolve() != item.absolute() or name in files:
            raise ValueError("ambiguous input " + name)
        files[name] = sha256(item.read_bytes()).hexdigest()
    assignments = {k: row for k, row in ledger.items()
                   if k.startswith(("search/", "gap/")) and subject in row["premises"]}
    return dict(subject=subject, question=question,
                assignments={k: row["premises"] for k, row in assignments.items()},
                files=files, records={k: v["sha256"] for k, v in entries.items()},
                artifacts=basis.artifacts(entries))


def fingerprint(snapshot):
    return sha256(encode(snapshot)).hexdigest()


def check(snapshot, expected, eligible, editions):
    if fingerprint(snapshot) != expected:
        raise ValueError("changed investigation inputs")
    claims = {("claim", link["id"], link["revision"])
              for link in snapshot["question"]["claim_links"]}
    if not claims or claims - set(eligible):
        raise ValueError("missing eligible evidence")
    require_editions(editions, claims)
    return sorted(claims)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    snapshot = capture("01", REALIZATION)
    print(fingerprint(snapshot))
    claims = check(snapshot, REALIZATION_PIN, *assess(ROOT.parent, Path(sys.argv[1])))
    print("01 closed within scope at the reviewed baseline.", len(claims),
          "eligible links. No operation or release decision.")
