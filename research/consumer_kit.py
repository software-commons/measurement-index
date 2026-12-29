"""Build the separately trusted inspection reader. Never install code from a data package."""

from io import BytesIO
from pathlib import Path
import posixpath
import re
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from commons_engine import digest, encode, parse
from . import dependency_example, scoped_package
from .ledger import ROOT

SOURCES = "ce776d224da29a89e9dbe3800017504c0a9d493d196740f67794b66c11e94034"
READER = "72e2eff4ba79b72d9a8470db53a3bb32eb440fbd"
ENGINE = "a86b40ced8a6c064b47033a14bcfcbd16f16a35f"


def guide(name, data, members):
    """Make out-of-kit repository references explicit while retaining local links."""
    def link(match):
        target = match[1]
        if target.startswith(("#", "https://", "http://")):
            return match[0]
        path, mark, fragment = target.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
        if path in members:
            return match[0]
        if not path.startswith(("docs/", "registry/", "research/", "tests/", "sces/")):
            raise ValueError("unexpected external guide target " + path)
        url = "https://github.com/software-commons/measurement-index/blob/" + READER
        return "](" + url + "/" + path + mark + fragment + ")"

    return re.sub(r"\]\(([^)]+)\)", link, data.decode()).encode()


def sources(engine):
    raw = (ROOT / "kit-sources.psv").read_bytes()
    if digest(raw) != SOURCES:
        raise ValueError("changed kit inventory")
    contents = {}
    for row in raw.decode().splitlines()[1:]:
        name, expected = row.split("|")
        external = name.startswith("commons_engine/") or name in ("LICENSE", "NOTICE")
        path = (engine if external else ROOT.parent) / name
        if path.resolve(strict=True) != path.absolute() or digest(data := path.read_bytes()) != expected:
            raise ValueError("different kit source " + name)
        target = "commons_engine/" + name if name in ("LICENSE", "NOTICE") else name
        contents[target] = data
    for name in contents:
        if name.endswith(".md"):
            contents[name] = guide(name, contents[name], contents)
    return contents


def example(candidate):
    with TemporaryDirectory() as folder:
        args = dependency_example.request(candidate, Path(folder))
        owner = args["inputs"][1].path.read_bytes()
    packages = [dict(document=p.sha256, owner=p.owner, namespaces=list(p.namespaces)) for p in args["inputs"]]
    host = dict(packages=packages, candidate=dependency_example.ARCHIVE, bodies=scoped_package.BODIES,
                operation=args["operation"], key=args["key"], plan=args["expected"],
                request=parse(args["raw"]), use=args["use"], semantics=sorted(args["semantics"]),
                computations=sorted(args["computations"]),
                installed=[[a, op, ref] for (a, op), ref in sorted(args["installed"].items())])
    return {"example/owner.zip": owner, "example/plan.json": args["plan"], "example/host.json": encode(host)}


def build(candidate, engine):
    members = sources(engine)
    members["sources.psv"] = (ROOT / "kit-sources.psv").read_bytes()
    members.update(example(candidate))
    for name in ("__main__.py", "README.md"):
        members[name] = (ROOT.parent / "consumer" / name).read_bytes()
    manifest = dict(reader=READER, engine=ENGINE, sources=SOURCES, candidate=dependency_example.ARCHIVE,
                    stage="inspection-only", files={k: digest(v) for k, v in members.items()})
    members["kit.json"] = encode(manifest)
    out = BytesIO()
    with ZipFile(out, "w") as archive:
        for name, data in sorted(members.items()):
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return out.getvalue()


if __name__ == "__main__":
    candidate, engine, target = map(Path, sys.argv[1:])
    raw = build(candidate, engine.resolve(strict=True))
    with target.open("xb") as output:
        output.write(raw)
    print(digest(raw))
