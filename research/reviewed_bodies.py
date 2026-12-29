"""Prepare the restricted successor's offline bodies. No active permission."""
from collections import defaultdict
from copy import deepcopy

from commons_engine import digest, encode, parse
from measurement import context, definition
from . import foundation as base, identities, use_resolution

RESOLUTION = "78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09"
SCHEMA = "schemas/domain/reviewed-record.schema.json"
RULE = "docs/reviewed-foundation.md"
RULE_PIN = "bc28ef350a4477a928796f69964918af1425d2cdbdd88a44cc716115c1615f90"
GUIDE = "research/reference-conditions.md"


def grammar(sources):
    """Derive a standalone closed grammar from the immutable original."""
    schema = parse(sources[base.SCHEMA].encode())
    schema["title"] = "MI-1 scoped review body"
    sha = dict(type="string", pattern="^[0-9a-f]{64}$")
    text = dict(type="string", minLength=1)
    nullable = dict(oneOf=[sha, {"type": "null"}])

    def closed(**props):
        return dict(type="object", properties=props, required=sorted(props), additionalProperties=False)

    control = closed(
        assessment=sha, receipt=sha, operation=text, reason=text,
        branch=dict(enum=[*sorted(base.BRANCHES), "conflict"]),
        decision=dict(enum=["accept", "narrow"]),
        family=dict(enum=["common", "coordinate", "sample", "scalar", "series"]),
        origin=dict(enum=["developer", "independent-answer"]),
        coupled_rejection=dict(oneOf=[{"type": "null"}, closed(
            controlling=text, operation=text, receipt=sha, response=dict(type="array", maxItems=0))]),
        roles=dict(type="object", additionalProperties=dict(type="array", items=text, uniqueItems=True)))
    additions = {
        "theory": dict(previous_basis=nullable),
        "operation": dict(controls=dict(type="object", minProperties=1, additionalProperties=control),
                          supplemental_conflict=nullable),
        "reference": dict(prior=closed(raw=sha, canonical=sha, design=sha,
                                       revision=dict(type="integer", minimum=1)),
                          design=closed(sha256=sha, rule=dict(type="object", minProperties=1))),
        "specification": dict(resolution=sha, comparison_guide=text),
    }
    for variant in schema["oneOf"]:
        extra = additions.pop(variant["properties"]["kind"]["const"])
        variant["properties"].update(extra)
        variant["required"].extend(sorted(extra))
    if additions:
        raise ValueError("missing body variant")
    return schema


def reference(data, review, bindings, evidence):
    original = data["definition"].encode()
    doc = parse(original)
    previous = digest(encode(doc))
    if digest(original) != data["sha256"] or previous != review["definition"]:
        raise ValueError("different original reference")
    old = review["design"]
    data["prior"] = dict(raw=data["sha256"], canonical=previous, design=old["sha256"],
                         revision=doc["revision"])
    doc["revision"] += 1
    for item in doc["evidence"]:
        ref = item["claim"]
        path = claim_path(ref["id"], ref["revision"])
        binding, = bindings[path]
        limit = review["uses"][path]
        if (item["use"] != limit["original"] or binding["definition"] != previous
                or binding["decision"] != limit["decision"] or binding["reason"] != limit["reason"]):
            raise ValueError("changed use")
        item["use"] = binding["use"]
    raw = encode(doc)
    pin = digest(raw)

    def resolve(key, rev):
        return evidence[claim_path(key, rev)].encode()

    checked = definition.inspect(raw, pin, owner=identities.OWNER, namespace="reference", resolve=resolve)
    if checked["unresolved"]:
        raise ValueError("missing claim")
    for uses in bindings.values():
        for binding in uses:
            binding["prior_definition"] = binding["definition"]
            binding["definition"] = pin
    rule = deepcopy(old["rule"])
    use = "strict-design/" + doc["id"] + "/"
    if rule["use"] != use + previous or digest(encode(rule)) != old["sha256"]:
        raise ValueError("changed design")
    rule["use"] = use + pin
    for axis, condition in rule["conditions"].items():
        if condition["meaning"] != use + previous + "/" + axis:
            raise ValueError("different condition")
        condition["meaning"] = rule["use"] + "/" + axis
    context.validate_rule(rule)
    data.update(definition=raw.decode(), sha256=pin, design=dict(rule=rule, sha256=digest(encode(rule))))


def claim_path(label, revision):
    return f"sces/records/claim/{label}--{revision}.json"


def theory(data, change, bindings):
    data["previous_basis"] = None
    if not change:
        return
    if (digest(data["finding"].encode()) != change["original"] or
            digest(change["text"].encode()) != change["proposed"]):
        raise ValueError("different subject amendment")
    previous = data["previous_basis"] = data["basis"]
    data["finding"] = change["text"]
    data["basis"] = digest(encode(dict(previous=previous, resolution=RESOLUTION,
                                       finding=change["proposed"], claims=sorted(bindings))))
    for uses in bindings.values():
        for binding in uses:
            if binding["basis"] != previous:
                raise ValueError("different subject basis")
            binding["basis"] = data["basis"]


def prepare(inputs, resolution, branches, references):
    for obj, pin in ((inputs, identities.INPUTS), (resolution, RESOLUTION),
                     (branches, use_resolution.reference_assessment.BRANCHES),
                     (references, use_resolution.REFERENCES)):
        if digest(encode(obj)) != pin:
            raise ValueError("different reviewed input")
    entries = identities.verify(inputs, identities.inventory())
    sources = base.documents()
    sources[SCHEMA] = encode(grammar(sources)).decode()
    del sources[base.SCHEMA], sources[base.RULE]
    sources[RULE] = base.text(RULE, RULE_PIN)
    guide = base.text(GUIDE, "4fdcfba4b342eca9e1a30dce54e1931b1718e05feb32e1be2c013d42d3c44870")
    tasks = base.build()
    scoped = dict(resolution, cutoff=inputs["cutoff"], claims=deepcopy(resolution["claims"]))
    spec = base.body(entries[identities.SPEC], tasks, scoped, sources)
    spec.update(resolution=RESOLUTION, comparison_guide=guide)
    bodies = {identities.SPEC: spec}
    uses = defaultdict(lambda: defaultdict(list))
    for path, row in scoped["claims"].items():
        for use in row["uses"]:
            slot = use.get("subject") or use.get("operation") or use["reference"]
            uses[slot][path].append(use)
    for slot, paths in resolution["slots"].items():
        if sorted(uses[slot]) != paths:
            raise ValueError("different scoped uses")
        entry = entries[slot]
        entry["claims"] = paths.copy()
        data = bodies[slot] = base.body(entry, tasks, scoped, sources)
        if data["kind"] == "theory":
            theory(data, resolution["revisions"].get(slot), uses[slot])
        elif data["kind"] == "reference":
            reference(data, references["references"][slot], uses[slot], spec["evidence"])
        else:
            op = branches["operations"][slot]
            controls = {key: resolution["controls"][key] for keys in op["branches"].values()
                        for key in keys}
            if entry["id"] != op["record"] or tasks[slot]["premises"] != op["premises"]:
                raise ValueError("different prerequisite graph")
            data.update(controls=controls, supplemental_conflict=op["supplement"])
    return entries, bodies, sources, tasks
