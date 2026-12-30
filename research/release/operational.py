"""Reproducible offline library and reference capability projection. No selection or grants."""

from io import BytesIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo

from commons_engine import Engine, VERSION, digest, encode, package_bytes, parse
from measurement import reference_reader as reader
from measurement.product import FILE
from .. import consumer_kit, extended_kit, scoped_review
from ..ledger import ROOT
from ..obligation_review import check
from ..reader_replay import verified

RULE = "docs/operational-foundation.md"
GUIDE = "docs/reference-reader.md"
EXTRA = {
    RULE: "6aea64aa1fe12b2f193229a7ef085fc9f6041c3a92e0263bb5f6f2be388ef200",
    GUIDE: "9fcd99ff8136aadfacfa24be8a911ca560733de1cfb23ef82e11c5685c2afc71",
    "measurement/reference_reader.py": "a6371b1f206016546e648bec0c8b6c1fd35a670e1d1c775bb5b30c69abf55515",
}
OPS = (reader.CALCULATE, reader.COMPARE)
POLICY = "mi-local-structure"


def feature(name, sha):
    return dict(id=reader.OWNER + "/" + name, revision=1, sha256=sha)


def library(engine):
    from .domain_reader import LEGACY, historical
    check(VERSION == "1.1.1", "engine version")
    files = {}
    for inventory, pin in (("kit-sources.psv", consumer_kit.SOURCES),
                           ("extended-sources.psv", extended_kit.EXTRA)):
        for line in verified(ROOT / inventory, pin).decode().splitlines()[1:]:
            name, expected = line.split("|")
            if name.startswith("consumer/"):
                continue
            if name in ("LICENSE", "NOTICE"):
                files["commons_engine/" + name] = verified(engine / name, expected)
            else:
                check(name not in files, "duplicate source")
                base = engine if name.startswith("commons_engine/") else ROOT.parent
                files[name] = verified(base / (historical(name) if name in LEGACY else name), expected)
    for name, pin in EXTRA.items():
        check(name not in files, "duplicate input")
        files[name] = verified(ROOT.parent / name, pin)
    manifest = dict(engine=consumer_kit.ENGINE, version=VERSION, operations=list(OPS),
                    methods=reader.METHODS, contract=GUIDE, rule=RULE,
                    files={k: digest(v) for k, v in files.items()})
    files["library.json"] = encode(manifest)
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name, raw in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, raw)
    return output.getvalue(), feature("library.json", digest(files["library.json"]))


def routes(records, files):
    targets, needed = {}, set()
    for key, entry in records.items():
        if entry["kind"] != "reference":
            continue
        body = parse(files["measurement/records/" + key + ".json"])
        method = body["selector"].removeprefix("ref/")
        check(method not in targets and method in reader.METHODS
              and reader.METHODS[method] == body["sha256"], "method drift")
        targets[method] = key
        todo = [key]
        while todo:
            node = todo.pop()
            if node not in needed:
                needed.add(node)
                todo.extend(e["id"] for e in records[node]["links"] if e["dependency"])
    check(targets.keys() == reader.METHODS.keys(), "reference scope")
    return targets, needed


def project(ancestor, implementation, source, edition):
    check(re.fullmatch("[0-9a-f]{40}", source) and edition != scoped_review.package.EDITION,
          "source and edition required")
    check(digest(ancestor) == scoped_review.ARCHIVE, "wrong predecessor")
    with ZipFile(BytesIO(ancestor)) as archive:
        doc = parse(archive.read("knowledge.json"))
        files = {p: archive.read(p) for p in doc["attachments"]}
    profile = parse(files[FILE])
    records = profile["records"]
    targets, needed = routes(records, files)
    rule = feature(RULE, EXTRA[RULE])
    meaning = feature(GUIDE, EXTRA[GUIDE])
    for key, entry in records.items():
        entry.update(revision=4, rule=rule)
        for edge in entry["links"]:
            edge["revision"] = 4
        for mapping in entry["evidence"].values():
            if POLICY in mapping:
                mapping[POLICY] = "4"
        if key in needed:
            for op in OPS:
                required = entry["operations"]["inspect"]["required"] + [meaning]
                entry["operations"][op] = dict(required=required, optional=[], computation=[implementation])
    for row in doc["records"]:
        row["facts"]["revision"]["value"] = 4
    doc["source"] = source
    doc["edition"] = doc["schema"]["edition"] = doc["rules"]["edition"] = edition
    doc["evidence"][POLICY].update(locator=RULE, revision="4")
    doc["coverage"]["scope"] = "MI-1 identity, prerequisites and conditional reference routes."
    files[FILE] = encode(profile)
    doc["attachments"][FILE] = digest(files[FILE])
    any_entry = next(iter(records.values()))
    semantics = [rule, meaning, any_entry["schema"], *any_entry["operations"]["inspect"]["required"]]
    routing = dict(targets=targets, participants=sorted(needed), implementation=implementation,
                   semantics=semantics, predecessor=scoped_review.ARCHIVE)
    Engine(doc)
    return doc, files, routing


def structure(doc, files, routing):
    """Observable projection before selection. No release, proof or approval digests."""
    profile = parse(files[FILE])
    records = profile["records"]
    rows = {}
    for row in doc["records"]:
        key = row["id"]
        entry = records[key]
        facts = {name: field["value"] for name, field in row["facts"].items()}
        check(facts == dict(kind=entry["kind"], namespace=entry["namespace"],
                            revision=entry["revision"],
                            body_sha256=digest(files["measurement/records/" + key + ".json"])),
              "projection mismatch")
        check([dict(relation=edge["role"], id=edge["id"]) for edge in entry["links"]]
              == [dict(relation=edge["relation"], id=edge["id"]) for edge in row["links"]],
              "link mismatch")
        rows[key] = dict(label=row["label"], aliases=row["aliases"], facts=facts,
                         links=entry["links"], operations=entry["operations"],
                         schema=entry["schema"], rule=entry["rule"],
                         claims=sorted(k for k in row["evidence"] if k != POLICY),
                         bindings={field: {k: v for k, v in refs.items() if k != POLICY}
                                   for field, refs in entry["evidence"].items()})
    check(rows.keys() == records.keys() and len(rows) == len(doc["records"]), "record scope")
    rules = {k: {f: v for f, v in rule.items() if f != "evidence"}
             for k, rule in doc["rules"]["operations"].items()}
    return encode(dict(profile=profile["profile"], projection=profile["projection"],
                       owner=profile["owner"], namespaces=profile["namespaces"],
                       limits=profile["limits"], fields=doc["schema"]["fields"], rules=rules,
                       records=rows, routing=routing))


def build(engine, ancestor, source, edition):
    lib, implementation = library(engine)
    doc, files, routing = project(ancestor, implementation, source, edition)
    package = package_bytes(doc, files)
    observation = structure(doc, files, routing)
    routing["structure"] = digest(observation)
    routing.update(library=digest(lib), archive=digest(package), knowledge=digest(encode(doc)),
                   edition=edition, source=source)
    return {"library.zip": lib, "foundation.zip": package, "routing.json": encode(routing),
            "structure.json": observation}


if __name__ == "__main__":
    engine, previous, source, directory = sys.argv[1:]
    output = Path(directory).resolve()
    check(not output.is_relative_to(ROOT.parent.resolve()), "external directory required")
    artifacts = build(Path(engine).resolve(), Path(previous).read_bytes(), source, "1.0.0-candidate.4")
    output.mkdir()
    for name, data in artifacts.items():
        with (output / name).open("xb") as stream:
            stream.write(data)
        print(digest(data), name)
