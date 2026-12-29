"""Isolated synthetic evidence interventions on the common projection."""

from commons_engine import Engine, digest, encode
from .common_example import example
from .ledger import ROOT

ORACLE = "186974f82ff3a387fdff41fcee625d814fd56658b412065dbff1f93416848022"
CASES = {
    "read": (dict(id="b"), "b", "b-revision", "b-a"),
    "find": (dict(query="TIME"), "b", "b-revision", "b-a"),
    "fields": (dict(left="a", right="c"), "c", "c-revision", "c-a"),
    "direct": (dict(id="b"), "a", "b-revision", "b-a"),
    "closure": (dict(id="d"), "b", "b-revision", "d-b"),
    "select": (dict(minimum=2), "c", "c-revision", "c-a"),
    "check": (dict(id="a", minimum=2), "a", "a-shared", "b-a"),
}
VARIANTS = ("baseline", "withdrawn", "conflicting", "record", "fact", "link", "reversed")


def pin(value):
    return digest(encode(value))


def document():
    doc = example()
    doc["evidence"] = {}

    def attach(item, label):
        if label in doc["evidence"]:
            raise ValueError("ambiguous evidence")
        item["evidence"] = [label]
        doc["evidence"][label] = dict(locator="synthetic/" + label, revision="1", status="supported")

    for name, op in doc["rules"]["operations"].items():
        attach(op, "operation-" + name)
    for row in doc["records"]:
        k = row["id"]
        attach(row, "record-" + k)
        for name, field in row["facts"].items():
            attach(field, "fact-" + k + "-" + name)
        for link in row["links"]:
            attach(link, "link-" + k + "-" + link["id"])
    doc["source"] = pin(doc["records"])
    return doc


def request(name, variant):
    args, record, fact, link = CASES[name]
    doc = document()
    target = None
    if variant == "reversed":
        doc["records"].reverse()
        doc["source"] = pin(doc["records"])
    elif variant != "baseline":
        target = {"record": "record-" + record, "fact": "fact-" + fact, "link": "link-" + link,
                  "withdrawn": "operation-" + name, "conflicting": "operation-" + name}[variant]
        doc["evidence"][target]["status"] = "conflicting" if variant == "conflicting" else "withdrawn"
    return dict(document=doc, operation=name, arguments=args.copy(), target=target)


def execute(case):
    doc = case["document"]
    result = Engine(doc, sha256=pin(doc)).run(case["operation"], **case["arguments"])
    response = dict(request=case, result=result)
    if case["operation"] == "fields" and result["value"] is not None:
        response["order"] = list(result["value"])
    return response


def replay():
    if digest((ROOT / "separate-oracle.md").read_bytes()) != ORACLE:
        raise ValueError("changed independent predictions")
    return {name + "/" + variant: execute(request(name, variant))
            for name in CASES for variant in VARIANTS}
