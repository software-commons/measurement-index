"""Candidate 2 only. See trace-expectations.md for the evidence convention."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent


def pinned(name, digest):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input {name}")
    return path


with ZipFile(pinned("mi-candidate-second.zip",
                    "45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c")) as z:
    doc = json.loads(z.read("knowledge.json"))
cases = json.loads(pinned("measurement-index/research/second-cases.json",
                          "f36035c920fb19c405182ca8f3ce31ff9cf30d786a4acd956f4ea0da0730f9c4").read_bytes())
records = {r["id"]: r for r in doc["records"]}


def trace(case):
    op = doc["rules"]["operations"][case["operation"]]
    kind = op["kind"]
    args = case["inputs"]
    keys = set(op["evidence"])

    def consult(identity):
        record = records[identity]
        keys.update(record["evidence"])
        return record

    def observe(record, fields):
        for field in fields:
            fact = record["facts"][field]
            if fact["value"] is None:
                raise ValueError("Unexpected unresolved field")
            keys.update(fact["evidence"])

    if kind == "get":
        record = consult(args["id"])
        observe(record, doc["schema"]["fields"])
        for link in record["links"]:
            keys.update(link["evidence"])
    elif kind == "search":
        for identity in records:
            consult(identity)
    elif kind == "compare":
        for arg in ("left", "right"):
            observe(consult(args[arg]), op["fields"])
    elif kind in ("traverse", "dependencies"):
        visited = set()

        def visit(identity):
            if identity in visited:
                return
            visited.add(identity)
            for link in consult(identity)["links"]:
                if link["relation"] == op["relation"]:
                    keys.update(link["evidence"])
                    if kind == "dependencies":
                        visit(link["id"])
                    else:
                        consult(link["id"])

        visit(args["id"])
    elif kind in ("filter", "rule"):
        if op["expression"] != {"lte": [{"input": "minimum"}, {"field": "revision"}]}:
            raise ValueError("Unexpected predicate")
        for identity in records if kind == "filter" else [args["id"]]:
            observe(consult(identity), ["revision"])
    else:
        raise ValueError(kind)
    if not keys <= doc["evidence"].keys():
        raise ValueError("Missing evidence binding")
    return dict(evidence=sorted(keys), unknown=[], explanation=op["explanation"])


if __name__ == "__main__":
    print(json.dumps([trace(case) for case in cases], separators=(",", ":")))
