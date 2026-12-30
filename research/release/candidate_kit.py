"""Assemble one offline kit from a verified first-edition build, without grants."""

from io import BytesIO
from pathlib import Path
import re
from zipfile import ZipFile

from commons_engine import digest, parse
from ..selection_projection import read
from . import companion, combined_lab
from .isolated_recorded import LIBRARY, require
from .owner_upgrade import ARCHIVE, DOC

SCRIPTS = {
    "research/release/external_consumer.py": "7119728c63f930dc215215ba1e3f310c57a674c56dcdb372092502ecdf00aa65",
    "research/release/owner_upgrade.py": "ea981a20117d3c0358a22c3ebace111de14fcfb8b997a25df1726ca8795302a5",
}
PRODUCT = {"foundation.zip", "library.zip", "cases.json", "routing.json"}


def specialize(name, raw, archive, document):
    require(digest(raw) == SCRIPTS[name], "different publisher template")
    for previous, current in ((ARCHIVE, archive), (DOC, document)):
        require(re.fullmatch("[a-f0-9]{64}", current) and current not in (ARCHIVE, DOC),
                "expected new digest")
        require(raw.count(previous.encode()) == 1, "unexpected input binding")
        raw = raw.replace(previous.encode(), current.encode())
    require(raw.count(combined_lab.EDITION.encode()) == 1, "unexpected edition binding")
    if name.endswith("/owner_upgrade.py"):
        old = b"    pin = issue(path, 4)"
        require(raw.count(old) == 1, "unexpected publisher target")
        raw = raw.replace(old, b'    reject(bad, issue(bad, 4), "wrong target")\n    pin = issue(path, 5)')
    return raw.replace(combined_lab.EDITION.encode(), b"1.0.0")


def assemble(root, output, target, head, manifest, report_pin):
    require(read(output, "candidate.json") == manifest, "changed candidate manifest")
    spec = parse(manifest)
    require(spec["source"] == target.SOURCE and spec["candidate"] == head and head != target.SOURCE
            and spec["approval"] is None and spec["selection"].keys() == target.OUTPUTS
            and spec["files"].keys() == PRODUCT and spec["files"]["library.zip"] == LIBRARY
            and spec["selection"][target.REPORT] == report_pin, "candidate identity mismatch")
    files = {"candidate.json": manifest}
    for name, expected in spec["files"].items():
        files[name] = read(output, name)
        require(digest(files[name]) == expected, "changed product " + name)
    for name, expected in spec["selection"].items():
        data = read(root, name)
        require(digest(data) == expected, "changed selection " + name)
        files["selection/" + Path(name).name] = data
    report = parse(files["selection/qualification.json"])
    routing = parse(files["routing.json"])
    with ZipFile(BytesIO(files["foundation.zip"])) as archive:
        knowledge = archive.read("knowledge.json")
    doc = parse(knowledge)
    require(doc["source"] == report["source_commit"] == target.SOURCE
            and doc["edition"] == report["dataset_version"] == target.EDITION
            and report["release"] == target.RELEASE and report["synthetic"] is False
            and report["selection_sha256"] == digest(files["selection/publication.json"])
            and report["artifacts"] == [dict(path=target.FOLDER + "claims.json",
                                             sha256=digest(files["selection/claims.json"]))]
            and digest(knowledge) == spec["document"] == routing["knowledge"]
            and routing["common"]["report_sha256"] == report_pin
            and routing["common"]["published"] is False and routing["approval"] is None
            and routing["archive"] == spec["files"]["foundation.zip"]
            and routing["library"] == LIBRARY, "inconsistent product")
    reading, guides = companion.reading_copy(files["library.zip"], target.SOURCE)
    for name in SCRIPTS:
        reading[name] = specialize(name, reading[name], routing["archive"], spec["document"])
    from . import project_terms
    terms = project_terms.from_source(companion.inventory(target.SOURCE))
    for name, data in terms.items():
        require(read(root, name) == data, "checkout terms drift")
    files.update(terms)
    files["README.md"] = read(root, "research/release/candidate-guide.md.in")
    from .domain_reader import attach
    attach(files, reading, target.SOURCE)
    info = dict(source=target.SOURCE, candidate=head, manifest=digest(manifest),
                document=spec["document"], report=report_pin, stage="candidate", approval=None,
                guides=guides, templates=SCRIPTS)
    return companion.pack(files, reading, info)
