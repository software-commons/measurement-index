"""Development review of all selected common operations. No admission decision."""

from hashlib import sha256
import json
import sys

from commons_engine import DataError, Engine, UnsupportedOperation, VERSION, digest, encode, parse

from .common_cases import cases
from .ledger import BRANCHES, ROOT, build
from .review_basis import ReviewBasis

INPUT = "5e561134b49211838d53fcd34cdb97292e5a5494897e0f274882ade0e41613c8"
ANSWERS = "07ce0a3fb4a3593b0be6b948004fa438c82c8b66660eea5e994c0471cbb9e9bc"
ENGINE = "a86b40ced8a6c064b47033a14bcfcbd16f16a35f"


def references(kind, branch):
    labels = [kind]
    if branch == "unsupported":
        labels.extend(["capability", "extension"])
    if branch == "unauthorized":
        labels.extend(["receipt", "historical"])
    if branch in ("conflict", "missing", "counterexample") or kind == "filter":
        labels.append("gaps")
    if kind == "traverse" and branch == "counterexample":
        labels.append("external")
    guards = ["arguments", "canonical", "trace", "approval", "replay"]
    if branch in ("conflict", "missing", "unauthorized"):
        guards.append("exclusion")
    if branch == "unauthorized":
        guards.append("refresh")
    if kind == "rule":
        guards.append("decisive")
    ids = ["authority-" + label for label in labels] + ["guard-" + k for k in guards]
    return [dict(kind="claim", id=k, revision=1) for k in ids]


def execute(request, reader):
    doc = request["document"]
    name, args = request["operation"], request["arguments"]
    phase = "open"
    try:
        engine = reader(doc, sha256=digest(encode(doc)))
        phase = "run"
        return engine.run(name, **args)
    except DataError as error:
        return dict(status="unsupported" if isinstance(error, UnsupportedOperation) else "invalid",
                    value=None, unknown=[], phase=phase, diagnostic=str(error))


def grade(key, request, expected, actual):
    # Compare canonical bytes to keep false distinct from 0 and null.
    for field in ("status", "value", "unknown"):
        if field not in actual or encode(actual[field]) != encode(expected[field]):
            return False
    _, kind, branch = key.split("/")
    name = request["operation"]
    if expected["status"] in {"invalid", "unsupported"}:
        phase, marker = {
            "malformed": ("run", "extraneous"),
            "unsupported": ("open", "unfamiliar"),
            "counterexample": ("open", "cyclic") if kind == "dependencies" else ("run", "ambiguous"),
        }[branch]
        return actual.get("phase") == phase and marker in actual.get("diagnostic", "")
    doc = request["document"]
    op = doc["rules"]["operations"][name]
    identity = dict(dataset=doc["dataset"], edition=doc["edition"], contract=doc["contract"],
                    sha256=digest(encode(doc)), source=doc["source"], engine="1.1.1", approval=None,
                    schema=doc["schema"]["id"], schema_edition=doc["schema"]["edition"],
                    rules_edition=doc["rules"]["edition"], schema_sha256=digest(encode(doc["schema"])),
                    rules_sha256=digest(encode(doc["rules"])))
    envelope = dict(operation=name, identity=identity, explanation=op["explanation"],
                    trace=[dict(identity=identity, evidence=doc["evidence"])],
                    input_sha256=digest(encode(request["arguments"])), operation_sha256=digest(encode(op)))
    if kind == "compare" and actual["value"] is not None and list(actual["value"]) != op["fields"]:
        return False
    return all(field in actual and encode(actual[field]) == encode(value)
               for field, value in envelope.items())


def report(reader=Engine):
    ledger = build()
    operations = [k for k, v in ledger.items() if k.count("/") == 1 and k.startswith("op/")
                  and v["owner"] == "common"]
    required = {k + "/" + branch for k in operations for branch in (*BRANCHES, "conflict")}
    inputs = dict(cases())
    answers = (ROOT / "common-answers.json").read_bytes()
    if sha256(answers).hexdigest() != ANSWERS:
        raise ValueError("changed independent answers")
    expected = parse(answers)
    if required != inputs.keys() or required != expected.keys():
        raise ValueError("common control inventory mismatch")
    if sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest() != INPUT:
        raise ValueError("changed independent review input")
    records, claims = {}, {}
    for key, request in sorted(inputs.items()):
        _, kind, branch = key.split("/")
        links = references(kind, branch)
        claims.update((ref["id"], ref) for ref in links)
        actual = execute(request, reader)
        records[key] = dict(request=request, expected=expected[key], actual=actual,
                            matched=grade(key, request, expected[key], actual), claims=links,
                            obligation=key if key in ledger else "op/" + kind)
        if kind == "compare" and type(actual.get("value")) is dict:
            records[key]["field_order"] = list(actual["value"])
    basis = ReviewBasis()
    evidence = basis.collect(claims.values())
    return dict(scope="development-only", engine=VERSION, required_engine_commit=ENGINE,
                inputs_sha256=INPUT, answers_sha256=sha256(answers).hexdigest(),
                operations=len(operations), branches=len(operations)*len(BRANCHES),
                tested=len(records), failed=sum(not c["matched"] for c in records.values()),
                selection=None, admission="inspection-only", controls=records,
                evidence=evidence, artifacts=basis.artifacts(evidence))


if __name__ == "__main__":
    result = report()
    sys.stdout.buffer.write(encode(result))
    raise SystemExit(int(bool(result["failed"])))
