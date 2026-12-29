"""Counterfactuals on a copy of the candidate's common document."""
from copy import deepcopy
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import Engine, digest, encode, parse

from .common_controls import execute
from .projection_review import ARCHIVE, DOCUMENT, ROOT, CASES, pinned


def challenge(doc, name, args, baseline, isolate):
    rows = {r["id"]: r for r in doc["records"]}
    ids = sorted(rows)
    if name == "lookup":
        for key in ids[:2]:
            rows[key]["aliases"].append("duplicate")
        args["id"] = "duplicate"
        return "invalid", None, [], ("run", "ambiguous")
    if name == "find":
        args["query"] = "*"
        return "unqualified", [], [], None
    if name == "closure":
        spec, = (row for row in rows.values() if not row["aliases"])
        spec["links"].append(dict(relation="needs", id=args["id"], evidence=["mi-local-structure"]))
        return "invalid", None, [], ("open", "cyclic")
    if name == "direct":
        row = rows[args["id"]]
        link, = row["links"]
        link["external"] = dict(dataset="external", edition="1.0.0", digest="a"*64)
        if not isolate:
            return "invalid", None, [], ("open", "requires local targets")
        link["relation"] = doc["rules"]["operations"][name]["relation"] = "remote"
        return "unresolved", [dict(link=deepcopy(link), resolved=False)], [dict(id=row["id"], field="remote")], None
    if name == "compare":
        target = args["right"]
        answer = deepcopy(baseline)
        answer["revision"].update(right=None, equal=None)
    elif name == "select":
        target = ids[0]
        answer = dict(matched=ids[1:], excluded=[], unresolved=[target])
    elif name == "check":
        target = args["id"]
        answer = None
    else:
        raise ValueError("unreviewed operation")
    rows[target]["facts"]["revision"]["value"] = None
    return "unresolved", answer, [dict(id=target, field="revision")], None


def trial(original, case, branch):
    name = case["operation"]
    doc = deepcopy(original)
    args = deepcopy(case["inputs"])
    op = doc["rules"]["operations"][name]
    authority = "authority-" + op["kind"]
    if branch == "malformed":
        args["unexpected"] = True
        expected = "invalid", None, [], ("run", "'unexpected'")
    elif branch == "unsupported":
        doc["requires"].remove(op["kind"])
        doc["requires"].append("unfamiliar")
        doc["requires"].sort()
        op["kind"] = "unfamiliar"
        expected = "unsupported", None, [], ("open", "unfamiliar")
    elif branch == "missing":
        doc["evidence"][authority]["status"] = "insufficient"
        expected = "unresolved", None, [], None
    elif branch == "counterexample" or (branch == "external" and name == "direct"):
        expected = challenge(doc, name, args, case["expect"]["value"], branch == "external")
    else:
        raise ValueError("unreviewed challenge")
    status, value, gaps, refusal = expected
    document = digest(encode(doc))
    observed = execute(dict(document=doc, operation=name, arguments=args), Engine)
    if (encode([observed["status"], observed["value"], observed["unknown"]]) !=
            encode([status, value, gaps])):
        raise ValueError("unexpected outcome " + name + "/" + branch)
    if refusal:
        phase, marker = refusal
        if observed.get("phase") != phase or marker not in observed.get("diagnostic", ""):
            raise ValueError("wrong rejection " + name)
    elif (observed["identity"]["sha256"] != document or observed["identity"]["approval"] is not None
          or observed["input_sha256"] != digest(encode(args))
          or observed["operation_sha256"] != digest(encode(op))
          or observed["explanation"] != op["explanation"]
          or observed["trace"][0]["evidence"][authority] != doc["evidence"][authority]):
        raise ValueError("unbound result " + name)
    return dict(operation=name, document=document, inputs=args, response=observed)


def review(doc):
    if digest(encode(doc)) != DOCUMENT:
        raise ValueError("changed projection")
    runs = {}
    for case in pinned(ROOT / "second-cases.json", CASES):
        if case["case"] != "positive":
            continue
        kind = doc["rules"]["operations"][case["operation"]]["kind"]
        for branch in ("malformed", "unsupported", "missing", "counterexample"):
            runs["op/" + kind + "/" + branch] = trial(doc, case, branch)
        if kind == "traverse":
            runs["op/traverse/external"] = trial(doc, case, "external")
    if len(runs) != 29 or digest(encode(doc)) != DOCUMENT:
        raise ValueError("incomplete or changed projection")
    return dict(document=DOCUMENT, cases=CASES, runs=runs, approval=None)


if __name__ == "__main__":
    path, = map(Path, sys.argv[1:])
    if digest(path.read_bytes()) != ARCHIVE:
        raise ValueError("changed archive")
    with ZipFile(path) as archive:
        report = review(parse(archive.read("knowledge.json")))
    sys.stdout.buffer.write(encode(report))
