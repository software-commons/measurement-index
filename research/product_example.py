"""Synthetic independent publishers, with provisional provenance only."""

from commons_engine import digest, encode, package_bytes
from measurement.product import FILE, PROFILE, LIMITS, LOSS, PROJECTION, Input
from .composite_example import method
from .limits_example import pin

SYSTEM = "a" * 32
PROGRAM = "b" * 32
VERSION = "0.1.0"
SPACE = "methods"


def feature(key):
    return digest(encode(pin(key)))


SEMANTICS = {feature(k) for k in ("units-schema", "units-rule", "formula-schema",
                                  "formula-rule", "quantity-typing")}
COMPUTATIONS = {feature("rational-calculation")}


def entry(kind, body, links=()):
    return dict(kind=kind, revision=1, namespace=SPACE, schema=pin(kind + "-schema"),
                rule=pin(kind + "-rule"), links=list(links),
                evidence={k: {"fixture": "1"} for k in body},
                operations={"derive": dict(required=[pin("quantity-typing")],
                                           optional=[pin("format-hint")],
                                           computation=[pin("rational-calculation")])})


def edge(key, kind, external=None):
    return dict(id=key, role="basis", kind=kind, namespace=SPACE, revision=1,
                dependency=True, external=external)


def example(parent=None, owner="unit-publisher"):
    system, program = method()
    if parent:
        bodies = {PROGRAM: program}
        records = {PROGRAM: entry("formula", program, [edge(SYSTEM, "units", parent)])}
    else:
        bodies = {SYSTEM: system}
        records = {SYSTEM: entry("units", system)}
    profile = dict(profile=PROFILE, projection=LOSS, namespaces=[SPACE], owner=owner,
                   foundation=parent, limits=LIMITS.copy(), records=records)
    return profile, bodies


def project(dataset, profile, bodies):
    files = {FILE: encode(profile)}
    basis = {"evidence": ["fixture"]}
    rows = []
    for key, entry_spec in sorted(profile["records"].items()):
        raw = encode(bodies[key])
        files["measurement/records/" + key + ".json"] = raw
        facts = {k: dict(value=entry_spec[k], **basis) for k in ("namespace", "kind", "revision")}
        facts["body_sha256"] = dict(value=digest(raw), **basis)
        links = []
        for ref in entry_spec["links"]:
            link = dict(relation=ref["role"], id=ref["id"], **basis)
            if ref["external"]:
                link["external"] = {k: ref["external"][k] for k in ("dataset", "edition", "digest")}
            links.append(link)
        rows.append(dict(id=key, label="example", aliases=[], facts=facts, links=links, **basis))
    doc = dict(contract="software-commons/1.0", dataset=dataset, edition=VERSION,
               source=digest(encode([profile, bodies])), requires=["get"],
               coverage=dict(scope="Synthetic structural test", limitations=["Identity projection"],
                             exclusions={"inference": "Provisional only"}),
               schema=dict(id=PROFILE, edition=VERSION, fields=PROJECTION.copy()),
               rules=dict(edition=VERSION, operations={
                   "lookup": dict(kind="get", explanation="Read projected identity", **basis)}),
               evidence={"fixture": dict(locator="research/product_example.py", revision="1",
                                         status="provisional")},
               records=rows)
    return doc, files


def write(root, owner, doc, files):
    doc["attachments"] = {k: digest(v) for k, v in files.items()}
    data = package_bytes(doc, files)
    sha = digest(encode(doc))
    path = root / (sha + ".zip")
    path.write_bytes(data)
    return Input(path, sha, owner, (SPACE,))


def external(source, dataset):
    return dict(dataset=dataset, edition=VERSION, digest=source.sha256, owner=source.owner)
