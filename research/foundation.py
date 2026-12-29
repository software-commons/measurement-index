"""Deterministic offline MI-1 candidate. No active selection or release authority."""

from pathlib import Path
import sys

from commons_engine import Engine, VERSION, digest, encode, package_bytes, parse
from measurement.product import FILE, LIMITS, LOSS, PROFILE, PROJECTION
from . import candidate_inputs, identities
from .decision_basis import DECISIONS
from .ledger import BRANCHES, ROOT, build, rows

SOURCE = "1e6a38513e793c3c63f5fb3ab2839c691482167c"
REGISTRY = "9f13a9f7fb2844492a3806ec5d2441177cc76017069becf9f66a717ca896139c"
SOURCES = "93827ebcd9236de6d22034ee3a4ef891432b203d8ea80a1a7869aa518d0f9252"
EDITION = "1.0.0-candidate.2"
REVISION = 2
SPACES = ["operation", "reference", "specification", "theory"]
SCHEMA = "schemas/domain/foundation-record.schema.json"
RULE = "docs/foundation.md"
FEATURE = "schemas/domain/product.schema.json"
POLICY = "mi-local-structure"


def text(path, pin):
    file = ROOT.parent / path
    if file.resolve(strict=True) != file.absolute():
        raise ValueError("indirect source " + path)
    raw = file.read_bytes()
    if digest(raw) != pin:
        raise ValueError("changed input " + path)
    return raw.decode("utf-8")


def documents():
    text("research/foundation-sources.psv", SOURCES)
    return {r["path"]: text(r["path"], r["sha256"])
            for r in rows(ROOT, "foundation-sources.psv", "path sha256")}


def feature(path, sources):
    return dict(id=identities.OWNER + "/" + path, revision=1 if path == FEATURE else REVISION,
                sha256=digest(sources[path].encode()))


def specification(inputs, sources):
    def subset(prefix):
        return {p: raw for p, raw in sources.items() if p.startswith(prefix)}

    records, verification = {}, {}
    for p, pin in inputs["records"].items():
        if p.startswith("sces/records/verification/"):
            verification[p] = pin
        else:
            records[p] = text(p, pin)
    methods = {p: text(p, pin["sha256"]) for p, pin in inputs["artifacts"].items()
               if p.startswith("sces/artifacts/methods/")}
    return dict(schemas=subset("schemas/domain/"), guides=subset("docs/"), methods=methods,
                evidence=records, verification=verification, bindings=inputs["claims"],
                artifacts=inputs["artifacts"], cutoff=inputs["cutoff"])


def body(item, tasks, inputs, sources):
    slot = item["origin"]["selector"]
    data = dict(kind=item["kind"], selector=slot, state="pre-seal", allocation=item["lead"])
    if slot == identities.SPEC:
        return dict(data, **specification(inputs, sources))
    if item["kind"] == "reference":
        origin = item["origin"]
        return dict(data, definition=text(origin["path"], origin["sha256"]), sha256=origin["sha256"])
    task = tasks[slot]
    data["task"] = dict(question=task["decision"], scope=task["required"],
                        challenge=task["test"], route=task["owner"])
    if item["kind"] == "operation":
        branches = dict(BRANCHES, supported=task["required"],
                        conflict="preserve conflicting evidence and withhold dependent conclusions")
        if task["owner"] == "description":
            branches.update(
                supported="conditional-description only, never a procedure output",
                unsupported="always unsupported-computation, report unsupported-interpretation separately",
                conflict="insufficient evidence subject to the diagnostic precedence in docs/specialist.md",
                counterexample="distinguish a failed premise from independently established inapplicability",
            )
        elif task["owner"] == "common":
            branches["conflict"] = "retain Engine conflicting authority status and null result"
        return dict(data, branches=branches)
    if slot == "21":
        return dict(data, finding=None, basis=None)
    return dict(data, finding=sources["research/decisions/" + slot + ".md"], basis=DECISIONS[slot][1])


def operations():
    def op(kind, explanation, **rest):
        return dict(kind=kind, explanation=explanation, evidence=[POLICY, "authority-" + kind], **rest)

    threshold = {"lte": [{"input": "minimum"}, {"field": "revision"}]}
    return {
        "lookup": op("get", "Read the identity, bindings and links of one foundation record."),
        "find": op("search", "Search local labels, aliases and opaque identifiers."),
        "compare": op("compare", "Compare projection metadata only.", fields=sorted(PROJECTION)),
        "direct": op("traverse", "Inspect direct local prerequisites.", relation="needs"),
        "closure": op("dependencies", "Order the transitive local prerequisites.", relation="needs"),
        "select": op("filter", "Select records by minimum product record revision.",
                     inputs=dict(minimum="integer"), expression=threshold),
        "check": op("rule", "Check one product record revision against a minimum.",
                    inputs=dict(minimum="integer"), expression=threshold, output="boolean"),
    }


def project(inputs):
    if VERSION != "1.1.1" or digest(encode(inputs)) != identities.INPUTS:
        raise ValueError("unexpected foundation basis")
    registry = identities.inventory()
    if digest(encode(registry)) != REGISTRY:
        raise ValueError("different allocation inventory")
    records = identities.verify(inputs, registry)
    tasks, sources = build(), documents()
    bodies = {slot: body(item, tasks, inputs, sources) for slot, item in records.items()}
    return render(records, bodies, tasks, inputs, sources, REVISION, SCHEMA, RULE, EDITION, SOURCE)


def render(records, bodies, tasks, inputs, sources, revision, schema, rule, edition, source):
    ledger = {POLICY: dict(status="policy", revision=str(revision), locator=rule)}
    claims = {}
    for p in inputs["claims"]:
        claim = parse(text(p, inputs["records"][p]).encode())
        key = claims[p] = claim["id"]
        if key in ledger:
            raise ValueError("ambiguous claim")
        ledger[key] = dict(status="provisional", revision=str(claim["revision"]),
                           locator="sces:claim/" + key)
    profile = dict(profile=PROFILE, projection=LOSS, owner=identities.OWNER, foundation=None,
                   namespaces=SPACES.copy(), limits=LIMITS.copy(), records={})
    common, files = [], {}
    for slot, item in sorted(records.items(), key=lambda pair: pair[1]["id"]):
        key = item["id"]
        data = bodies[slot]
        raw = encode(data)
        files["measurement/records/" + key + ".json"] = raw
        labels = sorted(claims.values()) if slot == identities.SPEC else sorted(claims[p] for p in item["claims"])
        basis = [POLICY, *labels]
        structural = dict(evidence=[POLICY])
        parents = [] if slot == identities.SPEC else [identities.SPEC, *tasks[slot]["premises"]]
        links, edges = [], []
        for parent in parents:
            target = records[parent]
            links.append(dict(relation="needs", id=target["id"], **structural))
            edges.append(dict(role="needs", id=target["id"], namespace=target["kind"],
                              kind=target["kind"], revision=revision, dependency=True, external=None))
        metadata = dict(namespace=item["kind"], kind=item["kind"], revision=revision)
        facts = {k: dict(value=v, **structural) for k, v in dict(metadata, body_sha256=digest(raw)).items()}
        common.append(dict(id=key, label=item["label"], aliases=item["aliases"], facts=facts,
                           links=links, evidence=basis))
        mapping = {}
        for field in data:
            refs = basis if field in ("task", "finding", "definition", "branches",
                                      "evidence", "bindings", "methods", "guides",
                                      "controls", "design", "comparison_guide") else [POLICY]
            mapping[field] = {label: ledger[label]["revision"] for label in refs}
        profile["records"][key] = dict(**metadata, schema=dict(feature(schema, sources), revision=revision),
                                       rule=dict(feature(rule, sources), revision=revision), evidence=mapping, links=edges,
                                       operations={"inspect": dict(required=[feature(FEATURE, sources)],
                                                                   optional=[], computation=[])})
    files[FILE] = encode(profile)
    rules = operations()
    doc = dict(contract="software-commons/1.0", dataset="measurement-index", edition=edition,
               source=source, requires=sorted(op["kind"] for op in rules.values()),
               coverage=dict(scope="MI-1 identity and prerequisite projection for offline review.",
                             limitations=["Pre-seal. All evidence uses await independent publication review.",
                                          "Read the domain attachments before interpreting a definition."],
                             exclusions={"rank": "No preference or utility model.",
                                         "compose": "No text composition rules."}),
               schema=dict(id=PROFILE, edition=edition, fields=PROJECTION.copy()),
               rules=dict(edition=edition, operations=rules), evidence=ledger, records=common,
               attachments={name: digest(raw) for name, raw in files.items()})
    Engine(doc)
    return doc, files


def package(inputs):
    doc, files = project(inputs)
    raw = package_bytes(doc, files)
    return raw, dict(source=SOURCE, edition=EDITION, engine=VERSION, inputs=identities.INPUTS,
                     knowledge=digest(encode(doc)), archive=digest(raw), size=len(raw),
                     records=len(doc["records"]), attachments=len(files), published=False)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("supply a pinned SCES checkout and a new ZIP path")
    output = Path(sys.argv[2])
    if output.suffix != ".zip":
        raise SystemExit("expected .zip")
    data, receipt = package(candidate_inputs.report(Path(sys.argv[1])))
    with output.open("xb") as stream:
        stream.write(data)
    sys.stdout.buffer.write(encode(receipt))
