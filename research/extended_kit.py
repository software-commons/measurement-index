"""Extend a byte-pinned historical inspection reader with reference examples."""

from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

from commons_engine import digest, encode, parse
from . import design_checks, elapsed_checks, finite_checks
from .consumer_kit import ROOT, guide
from .obligation_review import check, read_bodies
from .reader_replay import READER, verified
from .reference_inputs import examples
from .reference_replay import FAMILIES

EXTRA = "a038664a516a910604aa7321e60724f29a063a5a6a2c9f0c89da3ed300b14569"
SOURCE = "9bb3ebe4c6a50abe8b3d4cf704ee6e7e0f4434f3"


def samples(candidate):
    bodies = read_bodies(candidate.read_bytes())
    inputs = dict(examples())
    result = {}
    for prefix, reference in FAMILIES.items():
        key = prefix + "1"
        item = inputs[key]
        slot = "ref/" + reference
        case = dict(assessment=design_checks.fixture(bodies[slot]))
        if prefix == "d":
            packet, records = elapsed_checks.fixture(key, item)
            case.update(system=item["system"], records={k: parse(v) for (k, _), v in records.items()})
        else:
            packet, record = finite_checks.fixture(key, item)
            case.update(record=parse(record))
        result[slot] = dict(case, packet=packet)
    return encode(result)


def build(base, candidate):
    with ZipFile(BytesIO(verified(base, READER))) as original:
        files = {name: original.read(name) for name in original.namelist()}
    manifest = parse(files.pop("kit.json"))
    files["inspection.py"] = files.pop("__main__.py")
    files["inspection.md"] = files.pop("README.md").replace(b"](__main__.py)", b"](inspection.py)")
    files["example/references.json"] = samples(candidate)
    extra = files["extended-sources.psv"] = verified(ROOT / "extended-sources.psv", EXTRA)
    names = {"consumer/extended.py": "__main__.py", "consumer/extended.md": "README.md"}
    for row in extra.decode().splitlines()[1:]:
        path, expected = row.split("|")
        target = names.get(path, path)
        check(target not in files, "duplicate extended member")
        files[target] = verified(ROOT.parent / path, expected)
    for name in ("docs/elapsed.md", "docs/finite-references.md", "docs/reference-design.md"):
        files[name] = guide(name, files[name], files).replace(
            b"/blob/" + manifest["reader"].encode() + b"/", b"/blob/" + SOURCE.encode() + b"/")
    manifest.update(base=READER, extension=EXTRA, adapter_revision=SOURCE,
                    files={name: digest(data) for name, data in files.items()})
    files["kit.json"] = encode(manifest)
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, data in sorted(files.items()):
            item = ZipInfo(name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, data)
    return stream.getvalue()


if __name__ == "__main__":
    base, candidate, output = map(Path, sys.argv[1:])
    raw = build(base, candidate)
    with output.open("xb") as target:
        target.write(raw)
    print(digest(raw))
