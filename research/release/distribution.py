"""Project exact review bytes from a verified event kit and bind both identities."""

from io import BytesIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo

from commons_engine import digest, encode, parse

from .first_edition import Edition, read, require
from . import project_terms


def archive(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as package:
        for name, raw in sorted(files.items()):
            member = ZipInfo(name)
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            package.writestr(member, raw)
    return stream.getvalue()


def project(raw, source, candidate, tree, report, manifest, kit):
    require(digest(raw) == kit, "different event kit")
    for value, size in ((source, 40), (candidate, 40), (tree, 64), (report, 64)):
        require(re.fullmatch("[0-9a-f]{%d}" % size, value) and value != "0"*size, "invalid identity")
    require(source != candidate, "missing event")
    with ZipFile(BytesIO(raw)) as package:
        require(len(set(package.namelist())) == len(package.namelist()) == 252 + len(project_terms.PINS)
                and "domain.zip" in package.namelist(), "unexpected inventory")
        files = {key: package.read(key) for key in package.namelist()}
    project_terms.verify(files)
    require(archive(files) == raw, "noncanonical event kit")
    inventory = parse(files.pop("inventory.json"))
    require(inventory["files"] == {key: digest(value) for key, value in files.items()}
            and inventory["stage"] == "candidate" and inventory["report"] == report
            and inventory["manifest"] == manifest == digest(files["candidate.json"]), "inventory drift")
    record = parse(files["candidate.json"])
    require(record["tracked_blobs"] == tree and record["selection"][Edition.REPORT] == report
            and digest(files["selection/qualification.json"]) == report
            and record["document"] == inventory["document"], "unbound product")
    for item in (record, inventory):
        require(item.pop("candidate") == candidate and item["source"] == source
                and item["approval"] is None, "event mismatch")
    inventory.update(stage="distribution", tracked_blobs=tree)
    files["candidate.json"] = encode(record)
    inventory["manifest"] = digest(files["candidate.json"])
    guide = files["README.md"]
    old = b"binds the exact source and candidate,"
    require(guide.count(old) == 1, "unexpected guide")
    files["README.md"] = guide.replace(old, b"binds the source and selected file map,") + (
        b"\n## Independent verification\n\n"
        b"The distribution omits the event commit ID. Require the separately trusted\n"
        b"event record binding this ZIP, candidate manifest and selected file map\n"
        b"to the exact verified commit. Check the applicable authorization separately.\n"
        b"Identical files never transfer approval across commits.\n")
    inventory["files"] = {key: digest(value) for key, value in files.items()}
    files["inventory.json"] = encode(inventory)
    output = archive(files)
    proof = dict(source=source, candidate=candidate, tracked_blobs=tree, report=report,
                 event_manifest=manifest, event_kit=kit, distribution=digest(output),
                 distribution_manifest=inventory["manifest"], approval=None)
    return output, encode(proof)


def build(folder, destination, expected, *pins):
    raw = read(folder, "consumer.zip")
    data, proof = project(raw, *pins)
    record = parse(proof)
    require(expected == "rehearsal" or digest(data) == expected, "different reviewed distribution")
    if expected != "rehearsal":
        from .companion import inventory
        project_terms.from_source(inventory(record["source"]), required=True)
    require(not any(destination.resolve().is_relative_to(base) for base in
                    (folder.resolve(), Path(__file__).resolve().parents[2])), "use separate output")
    destination.mkdir()
    with (destination / "distribution.zip").open("xb") as stream:
        stream.write(data)
    with (destination / "event.json").open("xb") as stream:
        stream.write(proof)
    print("distribution", digest(data), record["distribution_manifest"], digest(proof))


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:])
