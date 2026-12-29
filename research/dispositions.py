"""Bind conditional investigation decisions without altering the original ledger."""

from collections import Counter
from pathlib import Path
import sys

from commons_engine import digest, encode, parse
from .ledger import BRANCHES, ROOT
from .obligation_review import check, pin
from .reader_replay import ROWS, verified

INVENTORY = "fda1c6d37e1628a061b2a6133d35180999beaf236e9625adc03e29cfed56d4ae"


def group(operations, references):
    ops = {"op/" + k for k in operations.split()}
    return ops | {op + "/" + branch for op in ops for branch in BRANCHES} | {
        "ref/" + k for k in references.split()}


GROUPS = {
    "scalar": group("abs add and eq ge gt if le lt multiply not or power", ""),
    "sample": group("max median min sum weighted-mean", ""),
    "series": group("applicability assess delta difference guard in-range interval lookup pareto "
                    "partition sequence union validate-method", ""),
    "coordinate": group("component covariance dot fit matmul optimize propagate prove simulate "
                        "specialized-test transcendental zip", ""),
    "common": group("compare filter rule", ""),
    "elapsed": group("subtract convert", "duration"),
    "finite": group("intersection count divide mean quantile ordinal-map",
                    "eligible-count proportion exposure-rate sample-mean empirical-quantile ordered-judgment"),
}


def dispositions(rows, reviews):
    selected = {}
    check(GROUPS.keys() == reviews.keys(), "review coverage")
    for group_id, slots in GROUPS.items():
        for key in sorted(slots):
            check(key not in selected and key in rows, "overlap or missing obligation")
            row = rows[key]
            check(row["previous"] == "open" and row["decision"] is None
                  and "holdout" not in row["review_triggers"], "ineligible investigation")
            check(pin(dict(slot=key, inputs={k: v for k, v in row.items() if k != "scope"}))
                  == row["scope"], "different scope")
            check(row["premises"] == {p: rows[p]["scope"] for p in row["direct"]}, "parent scope")
            selected[key] = dict(scope=row["scope"], review=group_id, basis=pin(reviews[group_id]),
                                 status="conditional-investigation")
    for key in selected:
        for parent in rows[key]["direct"]:
            check(parent in selected or (rows[parent]["previous"] == "closed-within-scope"
                  and rows[parent]["previous_basis"]), "missing premise for " + key)
    for key, row in rows.items():
        if key not in selected:
            status = "pending" if row["previous"] == "open" else "historical"
            selected[key] = dict(scope=row["scope"], status=status)
    return selected


def report(ledger):
    base = parse(verified(ledger, ROWS))
    inventory = parse(verified(ROOT / "dispositions.json", INVENTORY))
    for review in inventory.values():
        for path, expected in review.items():
            check(digest((ROOT.parent / path).read_bytes()) == expected, "review drift " + path)
    result = dispositions(base["rows"], inventory)
    counts = dict(Counter(item["status"] for item in result.values()))
    return dict(original=ROWS, reviews=inventory, rows=result, counts=counts,
                protected_decision=None, selection=None, approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(report(Path(sys.argv[1]))))
