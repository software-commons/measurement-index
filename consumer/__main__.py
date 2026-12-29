"""Isolated rehearsal against one fixed candidate and an independent owner fixture."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from commons_engine import Engine, VERSION, digest, encode, parse
from measurement import dependency_operations, product, reviewed


def require(condition, message):
    if not condition:
        raise ValueError(message)


def files(path):
    with ZipFile(path) as archive:
        manifest = parse(archive.read("kit.json"))
        names = archive.namelist()
        require(len(names) == len(set(names)) and
                set(names) == set(manifest["files"]) | {"kit.json"}, "different kit inventory")
        for name, expected in manifest["files"].items():
            require(digest(archive.read(name)) == expected, "different kit member " + name)
        return (archive.read("example/owner.zip"), archive.read("example/plan.json"),
                parse(archive.read("example/host.json")))


def inspect(kit, candidate):
    require(VERSION == "1.1.1", "different Engine")
    owner, plan, host = files(kit)
    raw = candidate.read_bytes()
    require(digest(raw) == host["candidate"], "different candidate")
    with TemporaryDirectory() as directory:
        paths = [Path(directory) / name for name in ("foundation.zip", "owner.zip")]
        inputs = []
        for path, content, item in zip(paths, (raw, owner), host["packages"], strict=True):
            path.write_bytes(content)
            inputs.append(product.Input(path, item["document"], item["owner"], tuple(item["namespaces"])))
        engine, attachments = Engine.open_product(paths[0], sha256=inputs[0].sha256)
        profile = parse(attachments[product.FILE])
        bodies, ids = {}, {}
        for key in profile["records"]:
            body = parse(attachments["measurement/records/" + key + ".json"])
            slot = body["selector"]
            require(slot not in ids, "duplicate selector")
            ids[slot] = key
            bodies[slot] = body
        checked = reviewed.check(bodies, owner=inputs[0].owner, expected_digest=host["bodies"])
        status = engine.run("lookup", id=ids["ref/duration"])["status"]
        installed = {(a, op): reader for a, op, reader in host["installed"]}
        args = dict(inputs=inputs, key=host["key"], operation=host["operation"],
                    plan=plan, expected=host["plan"], raw=encode(host["request"]),
                    use=host["use"], installed=installed, semantics=set(host["semantics"]),
                    computations=set(host["computations"]))
        result = dependency_operations.admit(**args)
        view = result["inspection"]
        cases = {}
        for missing in ("semantics", "computations"):
            variant = dict(args, **{missing: set()})
            refusal = dependency_operations.admit(**variant)
            require(refusal["admission"] == "withheld", "unexpected authorization")
            cases[missing] = refusal["outcome"]
        rows = view["dependencies"]
        require(status == "unqualified" and view["capability"] == "features-present"
                and result["admission"] == "withheld" and result["outcome"] == "unauthorized"
                and cases == {"semantics": "unsupported-interpretation",
                              "computations": "unsupported-computation"}, "different admission")
        return dict(candidate=host["candidate"], foundation=inputs[0].sha256, owner=inputs[1].sha256,
                    status=status, admission=result["admission"], outcome=result["outcome"],
                    missing=cases, records=len(ids), references=sorted(checked["references"]),
                    claims=len(checked["claims"]), uses=checked["uses"], pending=checked["pending"],
                    plan=digest(plan), calls={r["address"]: sorted(r["calls"]) for r in rows},
                    edges=sum(len(r["record"]["entry"]["links"]) for r in rows))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply the third inspection ZIP")
    sys.stdout.buffer.write(encode(inspect(Path(sys.argv[0]), Path(sys.argv[1]))))
