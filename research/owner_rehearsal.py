"""Disposable owner rehearsal. No authorization or execution."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

KIT = "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec"
LEDGER = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
DOC = "f87fb3223169a304f3e6d11478cd301574c95e742b8d3ca39a18b3761810e05b"
BASE = "software-commons/measurement-index"
COUNT = "2422bcb38cf84857936652f06b90e7dd"
DEFINITION = "3c8eb5f151075e7a6c21dea6baff1243ac4e88eb1cb39d22ba95a8e6f62c2b75"
MEANINGS = {
    "005fe2217125aea49da4642f2b9c5f06bfc3e61298ef726bf021bf9cbedffa16",
    "45b557ae40712bc480966a6a4f34505295bc471a5ecfc9b51b44b221295ad328",
    "de5c267212fcff6a5d6680de6a8bc23573c6228a71f898445a7c1ed3086a8989",
}
OWNER = "toy-arcade"
NS = "arcade-awards"
KEY = "4ffcd6e3869d41698ac703863de7ea42"
OP = "arcade-token-allocation"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(ok):
    if not ok:
        raise ValueError("Rehearsal invariant failed")


def pin(name, text):
    return dict(id=OWNER + "/" + name, revision=1, sha256=sha(text.encode()))


SCHEMA = pin("schema", "Exact keys count (digest), factor (integer), rule and limits (strings)")
RULE = pin("rule", "Require factor 3 and the current eligible-count definition")
MEANING = pin("meaning", "Three toy tokens per distinct eligible arcade event")
KERNEL = pin("kernel", "Exact multiplication of a nonnegative integer by three")


def publish(path):
    from commons_engine import encode, package_bytes

    imported = dict(dataset="measurement-index", edition="1.0.0-candidate.3", digest=DOC)
    foundation = dict(imported, owner=BASE)
    body = dict(count=DEFINITION, factor=3,
                rule="Multiply the supplied eligible count by factor to obtain toy tokens.",
                limits="One complete closed synthetic round with resolved event IDs only.")
    raw = encode(body)
    entry = dict(namespace=NS, kind="allocation", revision=1, schema=SCHEMA, rule=RULE,
                 evidence={field: {"toy": "1"} for field in body},
                 links=[dict(role="count", id=COUNT, namespace="reference", kind="reference",
                             revision=3, dependency=True, external=foundation)],
                 operations={OP: dict(required=[MEANING], optional=[], computation=[KERNEL])})
    profile = dict(profile="measurement/product/1", projection="identity-only",
                   limits=dict(depth=32, edges=4096, records=4096), owner=OWNER,
                   namespaces=[NS], foundation=foundation, records={KEY: entry})
    files = {"measurement/profile.json": encode(profile), f"measurement/records/{KEY}.json": raw}
    facts = dict(namespace=NS, kind="allocation", revision=1, body_sha256=sha(raw))
    record = dict(id=KEY, label="Toy tokens", aliases=[], evidence=["toy"],
                  facts={k: dict(value=v, evidence=["toy"]) for k, v in facts.items()},
                  links=[dict(id=COUNT, relation="count", external=imported, evidence=["toy"])])
    doc = dict(contract="software-commons/1.0", dataset=OWNER, edition="0.0.1", source=sha(raw),
               coverage=dict(scope="Synthetic round", exclusions={"use": "Inspection only"},
                             limitations=["No actual rewards"]),
               evidence={"toy": dict(locator="owner_rehearsal.py", revision="1", status="provisional")},
               schema=dict(id="measurement/product/1", edition="0.0.1",
                           fields={k: "integer" if k == "revision" else "string" for k in facts}),
               requires=["get"], records=[record],
               rules=dict(edition="0.0.1", operations={"lookup": dict(
                   kind="get", explanation="Read toy identity", evidence=["toy"])}),
               attachments={k: sha(v) for k, v in files.items()})
    path.write_bytes(package_bytes(doc, files))
    return sha(encode(doc))


def rehearse(ledger, path):
    from commons_engine import encode
    from measurement.product import Input
    from measurement.dependency_operations import inspect, admit

    with ZipFile(ledger) as data:
        check(sha(data.read("knowledge.json")) == DOC)
        records = json.loads(data.read("measurement/profile.json"))["records"]
        body = json.loads(data.read(f"measurement/records/{COUNT}.json"))
        check(body["selector"] == "ref/eligible-count")
        check(sha(body["definition"].encode()) == body["sha256"] == DEFINITION)
    owner_digest = publish(path)
    root = owner_digest + "/" + KEY
    calls = {root: [OP]}
    todo = [COUNT]
    while todo:
        key = todo.pop()
        address = DOC + "/" + key
        if address in calls:
            continue
        calls[address] = ["inspect"]
        for edge in records[key]["links"]:
            if edge["dependency"]:
                check(edge["external"] is None)
                todo.append(edge["id"])
    plan = encode(dict(profile="measurement/dependency-operations/1", root=root, calls=calls))
    check(sha(plan) == "66d89c0f96a5342d2a9b644fa914697edb2e6ff88725e0c885637f9ff13619fc")
    inputs = [Input(ledger, DOC, BASE, ("operation", "reference", "specification", "theory")),
              Input(path, owner_digest, OWNER, (NS,))]
    meanings = MEANINGS | {sha(encode(feature)) for feature in (SCHEMA, RULE, MEANING)}
    kernels = {sha(encode(KERNEL))}
    options = dict(plan=plan, expected=sha(plan), semantics=meanings, computations=kernels)
    full = inspect(inputs, KEY, OP, **options)
    missing = inspect(inputs, KEY, OP, **dict(options, semantics=meanings - {sha(encode(MEANING))}))
    absent = inspect(inputs, KEY, OP, **dict(options, computations=()))
    installed = {(a, op): pin("mock-" + op, "Simulated support only for " + op)
                 for a, ops in calls.items() for op in ops}
    denial = admit(inputs, KEY, OP, encode({"round": "fictional", "count": 2}),
                   use="toy-only", installed=installed, **options)
    check(full["capability"] == "features-present" and full["admission"] == "inspection-only")
    check({d["address"]: sorted(d["calls"]) for d in full["dependencies"]} == calls)
    check(missing["capability"] == "unsupported-interpretation")
    check(absent["capability"] == "unsupported-computation")
    for report, field, expected in ((missing, "missing", MEANING), (absent, "unavailable", KERNEL)):
        target = next(d for d in report["dependencies"] if d["address"] == root)
        check(target["calls"][OP][field] == [expected])
    check(denial["admission"] == "withheld" and denial["outcome"] == "unauthorized")
    issues = denial["issues"]
    receipts = sorted(i["document"] for i in issues if i["reason"] == "no-receipt")
    check(receipts == sorted([DOC, owner_digest]))
    check(sorted(i["address"] for i in full["dependencies"]) == sorted(calls))
    check({"reason": "no-trusted-decision"} in issues)
    return dict(owner=OWNER, namespace=NS, operation=OP, owner_document=owner_digest,
                owner_zip=sha(path.read_bytes()), plan=sha(plan), addresses=len(calls),
                imported="ref/eligible-count", inspection=full["admission"],
                supported=full["capability"], without_meaning=missing["capability"],
                without_kernel=absent["capability"], admission=denial["admission"],
                outcome=denial["outcome"], issues=sorted({i["reason"] for i in issues}),
                missing_receipts=len(receipts), scope="disposable-pre-seal")


if __name__ == "__main__":
    kit, ledger = map(Path, sys.argv[1:])
    check(sha(kit.read_bytes()) == KIT and sha(ledger.read_bytes()) == LEDGER)
    sys.path.insert(0, str(kit.resolve()))
    with tempfile.TemporaryDirectory() as directory:
        result = rehearse(ledger, Path(directory) / "arcade.zip")
    check(sha(kit.read_bytes()) == KIT and sha(ledger.read_bytes()) == LEDGER)
    sys.stdout.buffer.write(json.dumps(result, separators=(",", ":"), sort_keys=True).encode() + b"\n")
