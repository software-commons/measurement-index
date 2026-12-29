"""Inspect an owner-scoped declaration with an offline claim resolver."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import fields, name, pointer, require
from .method import check_ref

PROFILE = "measurement/definition/1"
TEXT = ("owner", "namespace", "id", "label", "scope", "output", "scale", "method",
        "requires", "missing", "comparison", "direction", "limitations")


def _collection(value, kind, path):
    require(type(value) is kind and value, path, "expected nonempty collection")
    if len(value) > 64:
        raise UnsupportedOperation(path + ": declaration limit")
    return value


def inspect(raw, expected_digest, *, owner, namespace, resolve):
    """resolve(id, revision) returns immutable local claim bytes or None."""
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected definition digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown definition profile")
    fields(doc, (*TEXT, "profile", "revision", "parameters", "operations", "evidence"), "")
    for key in TEXT:
        name(doc[key], "/" + key)
    require((doc["owner"], doc["namespace"]) == (owner, namespace),
            "/owner", "outside supplied authority")
    require(type(doc["revision"]) is int and 0 < doc["revision"] < 2**31,
            "/revision", "expected positive revision")
    for key, value in _collection(doc["parameters"], dict, "/parameters").items():
        name(value, pointer("/parameters", name(key, "/parameters")))
    seen = set()
    for i, value in enumerate(_collection(doc["operations"], list, "/operations")):
        path = pointer("/operations", i)
        require(name(value, path) not in seen, path, "duplicate operation")
        seen.add(value)
    seen.clear()
    unresolved = []
    for i, link in enumerate(_collection(doc["evidence"], list, "/evidence")):
        path = pointer("/evidence", i)
        fields(link, ("claim", "use"), path)
        name(link["use"], path + "/use")
        ref = link["claim"]
        check_ref(ref, path + "/claim")
        key = ref["id"], ref["revision"]
        require(key not in seen, path, "duplicate claim revision")
        seen.add(key)
        data = resolve(*key)
        if data is None:
            unresolved.append(ref)
            continue
        require(type(data) is bytes and digest(data) == ref["sha256"], path, "claim digest")
        claim = parse(data)
        require(type(claim) is dict and claim.get("kind") == "claim" and
                type(claim.get("revision")) is int and
                (claim.get("id"), claim["revision"]) == key, path, "claim identity")
    return dict(definition=doc, sha256=pin, unresolved=unresolved,
                evidence="unresolved" if unresolved else "bytes-matched",
                interpretation="not-assessed", execution="not-requested", admission="inspection-only")
