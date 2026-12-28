"""Derive the open investigation ledger without generating evidence or approvals."""

from csv import DictReader
from pathlib import Path
import json
import re

ROOT = Path(__file__).parent
SUBJECTS = {f"{i:02}" for i in range(1, 26)} | set("HAILMDCSRVBEP")
ROUTES = {"common", "composition", "domain", "description"}
BRANCHES = ("supported", "counterexample", "missing", "malformed", "unsupported", "unauthorized")


def rows(root, filename, header):
    with (root / filename).open(encoding="utf-8", newline="") as stream:
        reader = DictReader(stream, delimiter="|")
        if reader.fieldnames != header.split():
            raise ValueError(f"{filename} header")
        for row in reader:
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"{filename} malformed row {reader.line_num}")
            yield row


def build(root=ROOT):
    ledger = {}

    def add(key, decision, premises, test, evidence, owner):
        if key in ledger or not all((decision, test, evidence, owner)):
            raise ValueError(f"duplicate or incomplete obligation {key}")
        if not set(premises) <= ledger.keys():
            raise ValueError(f"missing premise at {key}")
        ledger[key] = dict(decision=decision, premises=premises, test=test,
                           required=evidence, owner=owner, review="open",
                           blocker="awaiting evidence and independent assessment")

    source = (root / "charter.md").read_text(encoding="utf-8")
    for line in source.splitlines():
        if re.match(r"^\| (?:[0-9]{2}|[A-Z]) · ", line):
            subject, artifact, challenge = (s.strip() for s in line.strip("|").split("|"))
            add(subject.split()[0], subject, [], challenge, artifact, "investigation")
    if set(ledger) != SUBJECTS:
        raise ValueError("charter inventory changed")
    for row in rows(root, "operations.psv", "family route members requires positive adverse"):
        if row["route"] not in ROUTES:
            raise ValueError("unknown operation route")
        deps = row["requires"].split()
        if not set(deps) <= SUBJECTS:
            raise ValueError("unknown subject")
        for member in row["members"].split():
            key = "op/" + member
            add(key, row["family"] + " / " + member, deps, row["adverse"],
                row["positive"], row["route"])
            for branch in BRANCHES:
                add(key + "/" + branch, branch, [key], row["adverse"],
                    "branch vector and independent expectation or reviewed exclusion", row["route"])
    for row in rows(root, "references.psv", "key premises operations settings challenge"):
        deps = row["premises"].split()
        if not set(deps) <= SUBJECTS:
            raise ValueError("unknown reference subject")
        deps += ["op/" + op for op in row["operations"].split()]
        add("ref/" + row["key"], row["key"], deps, row["challenge"], row["settings"], "reference")
    return ledger


if __name__ == "__main__":
    print(json.dumps(build(), sort_keys=True, ensure_ascii=True, indent=2))
