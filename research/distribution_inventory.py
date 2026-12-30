"""Enumerate actual development archive members and recorded reuse limits offline."""

from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from . import consumer_kit, extended_replay, reviewed_bodies
from .ledger import ROOT
from .obligation_review import check, read_bodies
from .reader_replay import ARCHIVE, READER, verified

PREMISES = "897f10a702a75cfe9e42d2e9a6a0e0dd70f336e1816ded7efd7ce365d919e145"
SI = "sces/artifacts/sources/si-9-401.pdf"
SI_PIN = "1122cf38e25b23d780a30607c68f7350b2b6d1f9970a89947aaa87a45ecbb20a"
ENGINE = "commons_engine/"


def inventory(folder):
    return {path.relative_to(ROOT.parent).as_posix(): path.read_bytes()
            for path in sorted((ROOT.parent / folder).rglob("*")) if path.is_file()}


def archives(raw, kind, engine=None):
    """Only for the verified development inputs, including the bundled example."""
    with ZipFile(BytesIO(raw)) as archive:
        names = archive.namelist()
        check(len(names) == len(set(names)), "duplicate archive entry")
        files = {name: archive.read(name) for name in names}
    check(not any(k.endswith(".pdf") or digest(v) == SI_PIN for k, v in files.items()),
          "unexpected original source file")
    if kind == "reader":
        index = parse(files["kit.json"])
        check(index["stage"] == "inspection-only" and index["engine"] == consumer_kit.ENGINE
              and index["files"] == {k: digest(v) for k, v in files.items() if k != "kit.json"},
              "application inventory")
        check({k: v for k, v in files.items() if k.startswith(ENGINE)} == engine, "engine distribution")
        nested = "example/owner.zip"
        check([k for k in files if k.endswith(".zip")] == [nested], "unexpected nested archive")
        example = archives(files[nested], "example")
    else:
        doc = parse(files["knowledge.json"])
        check(doc["attachments"] == {k: digest(v) for k, v in files.items() if k != "knowledge.json"}
              and all(k.endswith(".json") for k in files), "data attachments")
        example = None
    members = {}
    for name, contents in files.items():
        group = "engine" if name.startswith(ENGINE) else kind
        if name.startswith("example/"):
            group = "example"
        members[name] = dict(sha256=digest(contents), size=len(contents), group=group)
    return dict(sha256=digest(raw), size=len(raw), files=members, example=example)


def engine_files(engine):
    table = verified(ROOT / "kit-sources.psv", consumer_kit.SOURCES)
    result = {}
    for line in table.decode().splitlines()[1:]:
        name, pin = line.split("|")
        if name.startswith(ENGINE) or name in ("LICENSE", "NOTICE"):
            target = name if name.startswith(ENGINE) else ENGINE + name
            result[target] = verified(engine / name, pin)
    check(len(result) == 9 and all(ENGINE + k in result for k in ("LICENSE", "NOTICE")), "engine terms")
    return result


def originals(sources, artifacts):
    by_path = {}
    for key, source in sources.items():
        check(source["reuse"].strip() and source["locator"].strip(), "missing source terms")
        if "artifact" in source:
            item = source["artifact"]
            path = item["path"]
            check(path == SI and path in artifacts and item["sha256"] == SI_PIN and digest(artifacts[path]) == SI_PIN,
                  "unexpected source material")
            by_path.setdefault(path, []).append(key)
    check(set(by_path) == {SI} == {k for k in artifacts if k.startswith("sces/artifacts/sources/")},
          "source file inventory")
    return by_path


def contents(spec):
    from .release.domain_reader import LEGACY, historical
    base = reviewed_bodies.base
    base.text("research/foundation-sources.psv", base.SOURCES)
    documents = {r["path"]: base.text(historical(r["path"]) if r["path"] in LEGACY else r["path"],
                                      r["sha256"])
                 for r in base.rows(ROOT, "foundation-sources.psv", "path sha256")}
    texts = {}
    for section in ("evidence", "schemas", "methods", "guides"):
        for path, text in spec[section].items():
            raw = text.encode()
            check(path not in texts, "ambiguous text path")
            if path == reviewed_bodies.SCHEMA:
                expected = encode(reviewed_bodies.grammar(documents))
            elif path in LEGACY:
                expected = documents[path].encode()
            else:
                expected = (ROOT.parent / path).read_bytes()
            check(raw == expected, "embedded text drift " + path)
            texts[path] = dict(section=section, sha256=digest(raw))
    guide = reviewed_bodies.GUIDE
    check(spec["comparison_guide"].encode() == (ROOT.parent / guide).read_bytes(), "comparison guide")
    texts[guide] = dict(section="comparison_guide", sha256=digest(spec["comparison_guide"].encode()))
    return texts


def report(engine, data, reader, extended, premises):
    raw = verified(data, ARCHIVE)
    spec = read_bodies(raw)["specification"]
    review = parse(verified(premises, PREMISES))
    texts = contents(spec)
    artifacts = inventory("sces/artifacts")
    records = inventory("sces/records/source")
    sources = {path: parse(v) for path, v in records.items()}
    check(encode(review["sources"]) == encode({k: sources[k] for k in texts if k in sources})
          and encode(review["artifacts"]) == encode(spec["artifacts"])
          and review["artifacts"].keys() <= artifacts.keys(), "different evidence")
    originals_by_path = originals(sources, artifacts)
    source_rows = {k: dict(record=digest(records[k]), embedded=k in texts, terms=v)
                   for k, v in sources.items()}
    resources = {}
    for path, content in artifacts.items():
        projected = path in spec["artifacts"]
        if projected:
            check(digest(content) == spec["artifacts"][path]["sha256"], "artifact drift")
        resources[path] = dict(sha256=digest(content), size=len(content), referenced=projected,
                               embedded=path in texts, original_for=originals_by_path.get(path, []))
    check(len(sources) == 50 and len(resources) == 104 and len(texts) == 834, "inventory coverage")
    library = engine_files(engine)
    base = archives(verified(reader, READER), "reader", library)
    successor = archives(verified(extended, extended_replay.READER), "reader", library)
    check(base["example"] == successor["example"], "changed example")
    return dict(foundation=archives(raw, "foundation"), reader=base, extended=successor,
                evidence=PREMISES, source_records=source_rows, artifacts=resources,
                embedded_texts=texts, engine=consumer_kit.ENGINE,
                scope="development-inventory", distribution_approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(report(*map(Path, sys.argv[1:]))))
