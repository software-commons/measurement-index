"""Cross-check scoped foundation bodies after structural inspection and pinning."""
from collections import Counter, defaultdict

from commons_engine import DataError, digest, encode, parse

from . import context, definition
from .expression import require


def _reference(slot, body, uses, evidence, owner):
    raw = body["definition"].encode()

    def resolve(label, revision):
        path = f"sces/records/claim/{label}--{revision}.json"
        return evidence[path].encode() if path in evidence else None

    inspected = definition.inspect(raw, body["sha256"], owner=owner, namespace="reference", resolve=resolve)
    doc = inspected["definition"]
    prior = body["prior"]
    require(not inspected["unresolved"] and raw == encode(doc) and slot == "ref/" + doc["id"]
            and doc["revision"] == prior["revision"] + 1, slot, "reference identity or claims")
    expected = {}
    for row in doc["evidence"]:
        ref = row["claim"]
        expected[ref["id"], ref["revision"]] = row["use"]
    actual = {}
    for label, rev, entry in uses:
        require(entry["definition"] == body["sha256"] and entry["prior_definition"] == prior["canonical"]
                and entry["decision"] in ("accept", "narrow") and entry["reason"]
                and (entry["decision"] != "narrow" or entry["use"] == entry["reason"])
                and (label, rev) not in actual, slot, "reference restriction")
        actual[label, rev] = entry["use"]
    require(expected == actual, slot, "different reference use")
    design = body["design"]
    rule = design["rule"]
    axes = context.validate_rule(rule)
    use = "strict-design/" + doc["id"] + "/" + body["sha256"]
    require(digest(encode(rule)) == design["sha256"] and design["sha256"] != prior["design"]
            and rule["use"] == use and rule["operation"] == "match-design"
            and all(item == dict(meaning=use + "/" + key, relation="same-label", requires=[])
                    for key, item in axes.items()), slot, "different design scope")
    return inspected["sha256"]


def _operation(slot, body, uses):
    expected = Counter()
    branches = set()
    for key, control in body["controls"].items():
        require(control["operation"] == slot, slot, "different operation")
        branches.add(control["branch"])
        for role, labels in control["roles"].items():
            for label in labels:
                expected[key, control["branch"], control["assessment"], role, label] += 1
    if body["supplemental_conflict"] is not None:
        require("conflict" not in branches, slot, "ambiguous conflict basis")
        branches.add("conflict")
    require(branches == body["branches"].keys(), slot, "incomplete branch coverage")
    actual = Counter((u["control"], u["branch"], u["assessment"], u["role"], label)
                     for label, _, u in uses)
    require(actual == expected, slot, "different control roles")


def check(bodies, *, owner, expected_digest):
    """Require a separately trusted whole-set digest, never a self-issued approval."""
    require(digest(encode(bodies)) == expected_digest, "", "changed body set")
    try:
        return _check(bodies, owner)
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise DataError("malformed reviewed body") from exc


def _check(bodies, owner):
    spec = bodies["specification"]
    require(spec["selector"] == spec["kind"] == "specification", "", "wrong specification")
    grouped = defaultdict(list)
    claims = {}
    for path, record in spec["bindings"].items():
        claim = parse(spec["evidence"][path].encode())
        label, rev = claim["id"], claim["revision"]
        require(claim["kind"] == "claim" and type(rev) is int and
                path == f"sces/records/claim/{label}--{rev}.json" and label not in claims
                and record["uses"], path, "ambiguous claim")
        claims[label] = rev
        seen = set()
        for u in record["uses"]:
            targets = [k for k in ("reference", "subject", "operation") if k in u]
            require(len(targets) == 1 and type(u["original_index"]) is int and
                    u["original_index"] >= 0 and u["original_index"] not in seen, path, "ambiguous use")
            seen.add(u["original_index"])
            role = targets[0]
            slot = u[role]
            require(bodies[slot]["kind"] == ("theory" if role == "subject" else role),
                    path, "different binding kind")
            grouped[slot].append((label, rev, u))
    require(grouped.keys() == bodies.keys() - {"specification"}, "", "incomplete scoped uses")
    references = {}
    for slot, uses in grouped.items():
        body = bodies[slot]
        require(body["selector"] == slot, slot, "wrong selector")
        if body["kind"] == "reference":
            references[slot] = _reference(slot, body, uses, spec["evidence"], owner)
            doc = parse(body["definition"].encode())
            require(all(bodies.get("op/" + key, {}).get("kind") == "operation"
                        for key in doc["operations"]), slot, "unresolved operation")
        elif body["kind"] == "operation":
            _operation(slot, body, uses)
        else:
            require(body["kind"] == "theory", slot, "unknown body")
            if body["previous_basis"] is not None:
                paths = sorted({f"sces/records/claim/{k}--{r}.json" for k, r, _ in uses})
                basis = dict(previous=body["previous_basis"], resolution=spec["resolution"],
                             finding=digest(body["finding"].encode()), claims=paths)
                require(digest(encode(basis)) == body["basis"], slot, "different amendment")
            require((body["finding"] is None) == (body["basis"] is None)
                    and all(u["basis"] == body["basis"] for _, _, u in uses), slot, "different basis")
    return dict(references=references, claims=claims, uses=sum(map(len, grouped.values())),
                pending=sorted(k for k, v in bodies.items() if v["kind"] == "theory" and v["basis"] is None),
                admission="inspection-only")
