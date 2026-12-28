"""Derive the open investigation ledger without generating evidence or approvals."""

from csv import DictReader
from pathlib import Path
import json
import re

ROOT = Path(__file__).parent
SUBJECTS = {f"{i:02}" for i in range(1, 26)} | set("HAILMDCSRVBEP")
ROUTES = {"common", "composition", "domain", "description"}
BRANCHES = {
    "supported": "produce the scoped result with trace and any conversion",
    "counterexample": "refuse the advertised inference and identify the failed condition",
    "missing": "withhold the dependent result as insufficient-evidence",
    "malformed": "reject the invalid definition or request at its offending path",
    "unsupported": "name the unsupported interpretation or computation without a decision",
    "unauthorized": "deny active use and distinguish inspection from historical replay",
}


def parents(cell):
    found = []
    for first, last, letter in re.findall(r"\b(?:(\d\d)(?:–(\d\d))?|([A-Z]))\b", cell):
        if letter:
            found.append(letter)
        else:
            found.extend(f"{i:02}" for i in range(int(first), int(last or first) + 1))
    if not found or not set(found) <= SUBJECTS:
        raise ValueError("missing or invalid subject links")
    return found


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
            key = subject.split()[0]
            add(key, subject, parents(artifact) if key.isalpha() else [],
                challenge, artifact, "investigation")
    if set(ledger) != SUBJECTS:
        raise ValueError("charter inventory changed")
    reconciliation = (root / "reconciliation.md").read_text(encoding="utf-8")
    inventory = (root / "independent-scope.md").read_text(encoding="utf-8")
    leads = [line.strip("|").split("|") for line in inventory.splitlines()
             if line.startswith("| ")][1:]
    if len(leads) != 13:
        raise ValueError("changed independent inventory")
    for line in reconciliation.splitlines():
        if re.match(r"^\| \d+ ", line):
            n, cell, question = (s.strip() for s in line.strip("|").split("|"))
            title, adverse, sources = leads[int(n)-1]
            add("gap/" + n, title.strip(), parents(cell), adverse.strip(),
                question + " / " + sources.strip(), "independent discovery")
    if not all(f"gap/{i}" in ledger for i in range(1, 14)):
        raise ValueError("missing independent challenge")
    for row in rows(root, "search.psv", "id premises repository query"):
        add("search/" + row["id"], row["query"], parents(row["premises"]),
            "trace competing accounts, corrections and applicability limits",
            "query log and lead dispositions", row["repository"])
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
            for branch, expected in BRANCHES.items():
                add(key + "/" + branch, member + " / " + branch, [key],
                    row["adverse"], expected, row["route"])
    for row in rows(root, "references.psv", "key premises operations settings challenge"):
        deps = row["premises"].split()
        if not set(deps) <= SUBJECTS:
            raise ValueError("unknown reference subject")
        deps += ["op/" + op for op in row["operations"].split()]
        add("ref/" + row["key"], row["key"], deps, row["challenge"], row["settings"], "reference")
    return ledger


if __name__ == "__main__":
    print(json.dumps(build(), sort_keys=True, ensure_ascii=True, indent=2))
