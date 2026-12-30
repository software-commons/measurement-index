"""Account for the materials in the exact MI-1 distribution. No rights decision."""

from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from .. import distribution_inventory as historical
from . import candidate_kit, companion, registry_epochs as epochs, fifth
from .first_edition import Edition, require


def hashes(files):
    return {key: digest(value) for key, value in files.items()}


def unpack(raw, name, field, count):
    with ZipFile(BytesIO(raw)) as archive:
        require(len(set(archive.namelist())) == len(archive.namelist()) == count, "member inventory")
        files = {k: archive.read(k) for k in archive.namelist()}
    index = parse(files[name])
    require(index[field] == hashes({k: v for k, v in files.items() if k != name}), "changed inventory")
    require(all(not k.lower().endswith(".pdf") and digest(v) != historical.SI_PIN
                for k, v in files.items()), "original source in distribution")
    return files, index


def path(ref):
    return "sces/records/{kind}/{id}--{revision}.json".format(**ref)


def basis(rows, records):
    direct = {}
    for row in rows:
        claim = path(row["claim"])
        require(claim not in direct and parse(records[claim]) == row["claim"], "claim mismatch")
        direct[claim] = {}
        for edge in row["dependencies"]:
            key = path(edge)
            require(key not in direct[claim] and parse(records[key]) == edge
                    and path(edge["claim"]) == claim, "dependency mismatch")
            direct[claim][key] = path(edge["basis"])

    def resolve(key, seen):
        require(key not in seen, "circular basis")
        if key.startswith("sces/records/source/"):
            parents = [path(item) for item in parse(records[key])["upstream"]]
            result = {key}
        else:
            parents = direct[key].values()
            result = set()
        for parent in parents:
            result.update(resolve(parent, seen | {key}))
        return result

    return {key: dict(dependencies=edges, sources=sorted(resolve(key, set())))
            for key, edges in direct.items()}


def evidence(spec, outer, report, registry, paths):
    pins = hashes(registry)
    epochs.partition(pins)
    inputs = (spec["evidence"].keys() | spec["verification"].keys() | spec["artifacts"].keys()
              | fifth.SELECTED | {"sces/adoption.json"})
    require(len(inputs) == 1278 and digest(encode({k: pins[k] for k in inputs})) == report["inputs_sha256"],
            "selection input drift")
    embedded = historical.contents(spec)
    from . import domain_reader
    keys = embedded.keys() - {historical.reviewed_bodies.SCHEMA}
    sources = {k: domain_reader.historical(k) if k in domain_reader.LEGACY else k for k in keys}
    originals = companion.blobs(paths, set(sources.values()))
    require(len(embedded) == 834 and len(originals) == len(keys)
            and all(digest(originals[path]) == embedded[k]["sha256"] for k, path in sources.items()),
            "different embedded evidence")
    rows = parse(outer["selection/claims.json"])
    claims = basis(rows, registry)
    require(len(claims) == 219 and list(claims) == list(map(path, report["claims"]))
            and sum(len(row["dependencies"]) for row in claims.values()) == 252, "claim scope")
    checks = {}
    executions = {"research": set(), "independent-review": set()}
    for entry in report["verifications"]:
        key = path(entry["record"])
        require(key in inputs and pins[key] == entry["record_sha256"], "different verification")
        item = parse(registry[key])
        owner = path(item["claim"])
        trace = item["run"]["trace"]
        require(item["run"]["execution"] == entry["execution"]
                and item["conclusion"] == entry["result"] == "supported"
                and trace["path"] in inputs and pins[trace["path"]] == trace["sha256"]
                and (key in fifth.SELECTED or spec["verification"][key] == pins[key]),
                "different review record")
        executions[entry["phase"]].add(entry["execution"])
        require(owner in claims and item["claim_sha256"] == pins[owner]
                and item["phase"] == entry["phase"] and item["phase"] not in checks.setdefault(owner, {}),
                "wrong verification scope")
        checks[owner][item["phase"]] = key
    require(checks.keys() == claims.keys() and all(set(v) == executions.keys() for v in checks.values())
            and executions["research"].isdisjoint(executions["independent-review"]),
            "incomplete verification coverage")
    used = {k for row in claims.values() for k in row["sources"]}
    sources, artifacts = {}, {}
    for key, raw in registry.items():
        if key.startswith("sces/records/source/"):
            record = parse(raw)
            require(path(record) == key and record["reuse"].strip() and record["locator"].strip(),
                    "missing source terms")
            sources[key] = dict(sha256=pins[key], selected=key in used, embedded=key in embedded,
                                record=record)
        if key.startswith("sces/artifacts/"):
            if key in spec["artifacts"]:
                require(spec["artifacts"][key]["sha256"] == pins[key], "artifact mismatch")
            artifacts[key] = dict(sha256=pins[key], selected=key in inputs, embedded=key in embedded,
                                  reading="reading/" + key in outer, originals=[])
    for key, item in sources.items():
        if "artifact" in item["record"]:
            source = item["record"]["artifact"]
            target = artifacts[source["path"]]
            require(target["sha256"] == source["sha256"], "original mismatch")
            target["originals"].append(key)
    require(len(sources) == 52 and len(used) == 42 and used <= sources.keys() and len(artifacts) == 116
            and used == {k for k in sources if k in inputs}, "source inventory")
    return dict(texts=embedded, sources=sources, artifacts=artifacts, claims=claims,
                verifications=checks, inputs={k: pins[k] for k in inputs})


def check_credits(page):
    # The projected guide includes both source credits and unresolved-use limits.
    require(digest(page) == "a0a5206e07b39a2232f726d0886ba426cc3149348ba09deb75bc557ebbc7b495",
            "distribution source credits changed")


def inventory(raw, pin, engine, source, report_pin):
    require(digest(raw) == pin, "unexpected distribution")
    from . import domain_reader
    from . import project_terms
    outer, index = unpack(raw, "inventory.json", "files", 252 + len(project_terms.PINS))
    check_credits(outer["README.md"])
    domain, descriptor = unpack(outer["domain.zip"], "domain.json", "files", 171)
    foundation, doc = unpack(outer["foundation.zip"], "knowledge.json", "attachments", 118)
    library, lib = unpack(outer["library.zip"], "library.json", "files", 171)
    edition = Edition(source)
    manifest = parse(outer["candidate.json"])
    report = parse(outer["selection/qualification.json"])
    require(index["stage"] == "distribution" and index["approval"] is manifest["approval"] is None
            and digest(outer["candidate.json"]) == index["manifest"]
            and index["tracked_blobs"] == manifest["tracked_blobs"]
            and index["report"] == digest(outer["selection/qualification.json"]) == report_pin
            and index["source"] == doc["source"] == manifest["source"] == report["source_commit"] == source
            and index["document"] == manifest["document"] == digest(foundation["knowledge.json"])
            and report["dataset_version"] == doc["edition"] == edition.EDITION
            and report["synthetic"] is False and report["release"] == edition.RELEASE,
            "distribution scope")
    require(manifest["files"] == {k: digest(outer[k]) for k in candidate_kit.PRODUCT}
            and manifest["selection"] == {k: digest(outer["selection/" + Path(k).name]) for k in edition.OUTPUTS}
            and report["selection_sha256"] == digest(outer["selection/publication.json"])
            and report["artifacts"] == [dict(path=edition.FOLDER + "claims.json",
                                            sha256=digest(outer["selection/claims.json"]))], "selection mismatch")
    credits = historical.engine_files(engine)
    require(lib["engine"] == historical.consumer_kit.ENGINE
            and credits == {k: v for k, v in library.items() if k.startswith("commons_engine/")}
            and all(outer[k] == credits[k] for k in ("commons_engine/LICENSE", "commons_engine/NOTICE")),
            "engine credit drift")
    paths = companion.inventory(source)
    require(project_terms.verify(outer) == project_terms.from_source(paths), "project terms drift")
    reading, guides = companion.reading_copy(outer["library.zip"], source)
    corrected = companion.blobs(paths, domain_reader.CURRENT)
    require(domain_reader.build(outer["library.zip"], corrected) == outer["domain.zip"]
            and descriptor["approval"] is None, "domain installation drift")
    reading.update({k: v for k, v in corrected.items() if k.endswith(".md")})
    for name in candidate_kit.SCRIPTS:
        reading[name] = candidate_kit.specialize(name, reading[name], digest(outer["foundation.zip"]),
                                                index["document"])
    require(index["guides"] == guides and reading == {k[8:]: v for k, v in outer.items()
                                                     if k.startswith("reading/")}, "reading drift")
    original = companion.blobs(paths, reading.keys() | (library.keys() - credits.keys() - {"library.json"}))
    legacy = companion.blobs(paths, {domain_reader.historical(k) for k in corrected})
    require(all(domain[k] == original[k] and library[k] ==
                (legacy[domain_reader.historical(k)] if k in corrected else original[k])
                for k in library.keys() - credits.keys() - {"library.json"}),
            "reader source drift")
    changes = {k: digest(original[k]) for k, v in reading.items() if v != original[k]}
    require(changes.keys() == candidate_kit.SCRIPTS.keys() | guides["ancillary_sources"].keys(),
            "unaccounted reading transformation")
    registry = companion.blobs(paths, {k for k in paths if k.startswith("sces/")})
    spec, = [parse(v) for k, v in foundation.items() if k.startswith("measurement/records/")
             and "bindings" in parse(v)]
    result = evidence(spec, outer, report, registry, paths)
    for key, item in result["artifacts"].items():
        if item["originals"]:
            require(not item["embedded"] and not item["reading"]
                    and all(registry[key] not in v for group in (outer, foundation, library, domain)
                            for v in group.values()), "original source bytes in package")
    return dict(source=source, report=report_pin, distribution=pin, outer=hashes(outer),
                foundation=hashes(foundation), library=hashes(library), engine=hashes(credits),
                originals=hashes(original | legacy), domain=hashes(domain), transformed=changes, approval=None,
                evidence=result)


if __name__ == "__main__":
    archive, pin, engine, source, report, output = sys.argv[1:]
    data = encode(inventory(Path(archive).read_bytes(), pin, Path(engine).resolve(), source, report))
    with Path(output).open("xb") as stream:
        stream.write(data)
    print("materials", digest(data))
