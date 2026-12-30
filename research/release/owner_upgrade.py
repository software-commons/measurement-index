"""Exercise explicit downstream adoption without editing either source package."""

from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

AUTHOR = "13e18941dbd844d5cb9dd40db0715c0e0cbd2910ce9689af575aea0fcb743a2e"
LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"
ARCHIVE = "a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87"
DOC = "193a77eb28c8aec7dd0461bbf7d5ae2c52659a26b9d427a0f3538a6438167648"
RULE = "c41096a4fd5202b33fc6b467129638e94c77f111e9315631ec434a8df6980d16"


def require(value, message):
    if not value:
        raise ValueError(message)


def upgrade(owner, base, temp):
    from commons_engine import DataError, digest, encode, package_bytes, parse
    from measurement.product import Input
    from measurement.dependency_operations import inspect, admit

    upstream = Input(base, DOC, owner.BASE, ("operation", "reference", "specification", "theory"))
    with ZipFile(base) as z:
        require(digest(z.read("knowledge.json")) == DOC, "wrong document")
        records = parse(z.read("measurement/profile.json"))["records"]
    closure = {owner.COUNT}
    while True:
        expanded = closure | {e["id"] for k in closure for e in records[k]["links"] if e["dependency"]}
        if expanded == closure:
            break
        closure = expanded
    require(len(closure) == 20, "changed closure")
    previous = temp / "previous.zip"
    old = owner.publish(previous)
    with ZipFile(previous) as z:
        doc = parse(z.read("knowledge.json"))
        files = {k: z.read(k) for k in doc["attachments"]}
    name = "measurement/profile.json"
    profile = parse(files[name])
    original = files[f"measurement/records/{owner.KEY}.json"]
    meanings = owner.MEANINGS | {digest(encode(f)) for f in (owner.SCHEMA, owner.RULE, owner.MEANING)}
    kernels = {digest(encode(owner.KERNEL))}

    def request(path, pin, known):
        root = pin + "/" + owner.KEY
        calls = {DOC + "/" + key: ["inspect"] for key in closure}
        calls[root] = [owner.OP]
        plan = encode(dict(profile="measurement/dependency-operations/1", root=root, calls=calls))
        inputs = [upstream, Input(path, pin, owner.OWNER, (owner.NS,))]
        options = dict(plan=plan, expected=digest(plan), semantics=known, computations=kernels)
        view = inspect(inputs, owner.KEY, owner.OP, **options)
        require({r["address"]: sorted(r["calls"]) for r in view["dependencies"]} == calls,
                "unexpected operations")
        return inputs, options, calls, view

    def reject(path, pin, reason):
        try:
            request(path, pin, meanings | {RULE})
        except DataError as error:
            require(reason in str(error), str(error))
            return str(error)
        raise ValueError("accepted " + reason)

    stale = reject(previous, old, "foundation mismatch")
    imported = dict(dataset="measurement-index", edition="1.0.0-rehearsal.4", digest=DOC)
    profile["foundation"] = dict(imported, owner=owner.BASE)
    entry = profile["records"][owner.KEY]
    entry["links"][0]["external"] = profile["foundation"]
    entry["revision"] = 2
    record, = doc["records"]
    record["links"][0]["external"] = imported
    record["facts"]["revision"]["value"] = 2
    doc["edition"] = doc["schema"]["edition"] = doc["rules"]["edition"] = "0.0.2"

    def issue(path, revision):
        entry["links"][0]["revision"] = revision
        files[name] = encode(profile)
        doc["source"] = doc["attachments"][name] = digest(files[name])
        path.write_bytes(package_bytes(doc, files))
        return digest(encode(doc))

    bad = temp / "wrong.zip"
    wrong = reject(bad, issue(bad, 3), "wrong target")
    path = temp / "next.zip"
    pin = issue(path, 4)
    unknown = request(path, pin, meanings)[3]
    require(unknown["capability"] == "unsupported-interpretation", "inherited new rule")
    inputs, options, calls, view = request(path, pin, meanings | {RULE})
    old_root = old + "/" + owner.KEY
    old_calls = {owner.DOC + "/" + k: ["inspect"] for k in closure}
    old_calls[old_root] = [owner.OP]
    old_plan = encode(dict(profile="measurement/dependency-operations/1", root=old_root,
                           calls=old_calls))
    require(digest(old_plan) == "66d89c0f96a5342d2a9b644fa914697edb2e6ff88725e0c885637f9ff13619fc",
            "changed predecessor plan")
    try:
        inspect(inputs, owner.KEY, owner.OP,
                **dict(options, plan=old_plan, expected=digest(old_plan)))
    except DataError as error:
        require("different root or operation" in str(error), str(error))
    else:
        raise ValueError("inherited predecessor plan")
    require(view["capability"] == "features-present" and view["admission"] == "inspection-only",
            "unexpected access")
    rows = {r["address"]: r for r in view["dependencies"]}
    local = rows[pin + "/" + owner.KEY]
    require(local["owner"] == owner.OWNER and encode(local["record"]["body"]) == original
            and all(rows[DOC + "/" + k]["owner"] == owner.BASE for k in closure), "changed ownership")
    reference = rows[DOC + "/" + owner.COUNT]["record"]["body"]
    require(reference["selector"] == "ref/eligible-count" and
            digest(reference["definition"].encode()) == reference["sha256"] ==
            parse(original)["count"] == owner.DEFINITION, "substituted meaning")
    installed = {(k, op): owner.pin("mock-" + op, "Synthetic " + op) for k, ops in calls.items()
                 for op in ops}
    denial = admit(inputs, owner.KEY, owner.OP, encode({"count": 2}), installed=installed,
                   use="toy-only", **options)
    require(denial["outcome"] == "unauthorized" and denial["admission"] == "withheld"
            and sorted(i["document"] for i in denial["issues"] if i["reason"] == "no-receipt")
            == sorted([DOC, pin]) and {"reason": "no-trusted-decision"} in denial["issues"],
            "unearned authority")
    return encode(dict(previous=old, successor=pin, foundation=DOC, body=digest(original),
                       plan=options["expected"], rejected_plan=digest(old_plan),
                       stale=stale, revision=wrong, addresses=len(rows),
                       missing_rule=unknown["capability"], scope=view["admission"], approval=None))


def main(folder):
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    author = Path(__file__).resolve().parents[1] / "owner_rehearsal.py"
    library, base = folder / "library.zip", folder / "foundation.zip"

    def verify(path, pin):
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == pin, path.name)
        return raw

    with TemporaryDirectory() as t:
        temp = Path(t)
        (temp / author.name).write_bytes(verify(author, AUTHOR))
        (temp / library.name).write_bytes(verify(library, LIBRARY))
        (temp / base.name).write_bytes(verify(base, ARCHIVE))
        sys.path[:0] = [str(temp), str(temp / library.name)]
        import owner_rehearsal
        result = upgrade(owner_rehearsal, temp / base.name, temp)
        for path, pin in ((library, LIBRARY), (base, ARCHIVE), (author, AUTHOR)):
            verify(path, pin)
            verify(temp / path.name, pin)
    sys.stdout.buffer.write(result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
