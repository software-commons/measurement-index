"""Independent integration probes of a disposable owner's declared contract."""

from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
AUTHOR = "13e18941dbd844d5cb9dd40db0715c0e0cbd2910ce9689af575aea0fcb743a2e"
PLAN = "66d89c0f96a5342d2a9b644fa914697edb2e6ff88725e0c885637f9ff13619fc"
BODY = "b8f5d8e0834c223177be0fa68f6a49cf681d767c6881e68f991b64954e444d98"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def copy_verified(source, target, expected):
    raw = source.read_bytes()
    require(sha256(raw).hexdigest() == expected, "changed input " + source.name)
    target.write_bytes(raw)


def altered(path, original, key, changes):
    from commons_engine import digest, encode, package_bytes, parse

    with ZipFile(original) as archive:
        doc = parse(archive.read("knowledge.json"))
        files = {name: archive.read(name) for name in doc["attachments"]}
    name = "measurement/records/" + key + ".json"
    files[name] = encode(parse(files[name]) | changes)
    changed = digest(files[name])
    doc["attachments"][name] = doc["source"] = changed
    doc["records"][0]["facts"]["body_sha256"]["value"] = changed
    path.write_bytes(package_bytes(doc, files))
    return digest(encode(doc))


def local_review(view, owner):
    from commons_engine import digest, encode

    root, = [d for d in view["dependencies"] if d["owner"] == owner.OWNER]
    target, = [d for d in view["dependencies"] if d["address"] == owner.DOC + "/" + owner.COUNT]
    body = root["record"]["body"]
    reference = target["record"]["body"]
    require(reference["selector"] == "ref/eligible-count"
            and digest(reference["definition"].encode()) == reference["sha256"] == owner.DEFINITION,
            "wrong imported method")
    if body["count"] != reference["sha256"]:
        return "wrong-reference"
    if type(body["factor"]) is not int or body["factor"] != 3:
        return "wrong-factor"
    if digest(encode(body)) != BODY:
        return "changed-body"
    return "matches-example"


def exercise(owner, folder, ledger):
    from commons_engine import DataError, digest, encode, parse
    from measurement.dependency_operations import inspect
    from measurement.product import Input

    original = folder / "owner.zip"
    identity = owner.publish(original)
    with ZipFile(ledger) as archive:
        records = parse(archive.read("measurement/profile.json"))["records"]
    keys = {owner.COUNT}
    while True:
        expanded = keys | {edge["id"] for key in keys for edge in records[key]["links"] if edge["dependency"]}
        if expanded == keys:
            break
        keys = expanded
    require(len(keys) == 20, "different prerequisite graph")
    upstream = Input(ledger, owner.DOC, owner.BASE, ("operation", "reference", "specification", "theory"))
    meanings = owner.MEANINGS | {digest(encode(r)) for r in (owner.SCHEMA, owner.RULE, owner.MEANING)}
    kernels = {digest(encode(owner.KERNEL))}

    def inspect_owner(path, pin, *, omit=False, substitute=False, unknown=False):
        root = pin + "/" + owner.KEY
        calls = {owner.DOC + "/" + key: ["inspect"] for key in sorted(keys)}
        if omit:
            del calls[owner.DOC + "/" + owner.COUNT]
        if substitute:
            calls[owner.DOC + "/" + owner.COUNT] = [owner.OP]
        calls[root] = [owner.OP]
        plan = encode(dict(profile="measurement/dependency-operations/1", root=root, calls=calls))
        if pin == identity and not omit and not substitute:
            require(digest(plan) == PLAN, "independent plan mismatch")
        return inspect([upstream, Input(path, pin, owner.OWNER, (owner.NS,))], owner.KEY, owner.OP,
                       plan=plan, expected=digest(plan), semantics=() if unknown else meanings,
                       computations=() if unknown else kernels)

    report = {}
    for name, changes, expected in (
            ("original", {}, "matches-example"),
            ("substitution", {"count": "f" * 64}, "wrong-reference"),
            ("factor", {"factor": 4}, "wrong-factor"),
            ("scope", {"limits": "Any round"}, "changed-body")):
        path = folder / (name + ".zip")
        pin = altered(path, original, owner.KEY, changes)
        require((pin == identity) == (not changes), "wrong document identity")
        view = inspect_owner(path, pin)
        verdict = local_review(view, owner)
        require(view["capability"] == "features-present" and view["admission"] == "inspection-only"
                and verdict == expected, "unexpected scope")
        report[name] = dict(document=pin, capability=view["capability"], local=verdict)
    try:
        inspect_owner(original, identity, omit=True)
    except DataError as error:
        require("dependency closure" in str(error), "wrong omission")
        report["omission"] = str(error)
    else:
        raise ValueError("accepted incomplete plan")
    for name, options in (("substitute-operation", dict(substitute=True)), ("both-gaps", dict(unknown=True))):
        view = inspect_owner(original, identity, **options)
        require(view["capability"] == "unsupported-interpretation", "missing interpretation")
        if name == "both-gaps":
            root, = [row for row in view["dependencies"] if row["owner"] == owner.OWNER]
            require(root["calls"][owner.OP] == dict(declared=True, missing=[owner.MEANING],
                                                    unavailable=[owner.KERNEL]), "lost capability gap")
        report[name] = view["capability"]
    return encode(dict(cases=report, plan=PLAN, approval=None, synthetic=True))


def main(reader, data):
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        kit, ledger = folder / "reader.zip", folder / "ledger.zip"
        copy_verified(ROOT / "owner_rehearsal.py", folder / "owner_rehearsal.py", AUTHOR)
        sys.path.append(str(folder))
        import owner_rehearsal as owner
        copy_verified(reader, kit, owner.KIT)
        copy_verified(data, ledger, owner.LEDGER)
        sys.path.append(str(kit))
        result = exercise(owner, folder, ledger)
        for path, pin in ((kit, owner.KIT), (ledger, owner.LEDGER), (reader, owner.KIT), (data, owner.LEDGER)):
            require(sha256(path.read_bytes()).hexdigest() == pin, "changed archive")
        sys.stdout.buffer.write(result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
