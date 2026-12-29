"""Trace investigation dependencies. Never skip validation or grant eligibility."""

from collections import defaultdict
from pathlib import Path
import sys

from .decision_basis import reconciled
from .ledger import BRANCHES, SUBJECTS, build
from .packet import encode
from .review_basis import ReviewBasis


def project(ledger):
    """Build in ledger order, rejecting missing, forward or duplicate edges."""
    rows = {}
    affected = defaultdict(list)
    expected = build()
    if ledger.keys() != expected.keys():
        raise ValueError("changed obligation inventory")
    for name, item in ledger.items():
        if any(item[k] != expected[name][k] for k in ("owner", "premises", "test", "required", "decision")):
            raise ValueError("changed obligation " + name)
        parents = list(item["premises"])
        if name.startswith("ref/"):
            # A reference consumes an operation together with its adverse behavior.
            parents.extend(op + "/" + b for op in item["premises"]
                           if op.startswith("op/") for b in BRANCHES)
        if len(set(parents)) != len(parents) or not set(parents) <= rows.keys():
            raise ValueError("invalid premise order at " + name)
        ancestors = set(parents)
        for p in parents:
            ancestors.update(rows[p]["ancestors"])
        for p in sorted(ancestors):
            affected[p].append(name)
        closed = item["review"] == "closed-within-scope"
        if closed != bool(item.get("basis")) or item["review"] not in ("open", "closed-within-scope"):
            raise ValueError("inconsistent decision at " + name)
        candidates = {}
        history = {}
        for link in item.get("claim_links", []):
            path = ReviewBasis.identity(link)
            if path in candidates or path in history:
                raise ValueError("duplicate link " + path)
            target = history if link["evidence"] == "superseded" else candidates
            target[path] = link
        if name in SUBJECTS and closed and len(candidates) != item["eligible_links"]:
            raise ValueError("unreconciled claim count")
        rows[name] = dict(direct=parents, ancestors=sorted(ancestors),
                          question=item["decision"], requirement=item["required"],
                          challenge=item["test"], owner=item["owner"],
                          basis=item.get("basis"), review=item["review"],
                          open_dependencies=sorted(p for p in ancestors if not rows[p]["basis"]),
                          leads=candidates, historical=history)
    operations = {k for k in rows if k.startswith("op/") and k.count("/") == 1}
    branches = {k for k in rows if k.startswith("op/") and k.count("/") > 1}
    references = {k for k in rows if k.startswith("ref/")}
    if (len(operations) != 70 or len(references) != 7 or not SUBJECTS <= rows.keys()
            or branches != {op + "/" + b for op in operations for b in BRANCHES}):
        raise ValueError("incomplete impact inventory")
    return dict(scope="investigation-only", obligations=rows,
                affected={k: sorted(affected[k]) for k in rows},
                open=sorted(k for k, row in rows.items() if not row["basis"]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(project(reconciled(Path(sys.argv[1])))))
