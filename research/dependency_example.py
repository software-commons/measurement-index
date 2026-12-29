"""Synthetic declaration only. No live observations, calculations or grants."""
from commons_engine import digest, encode
from measurement import dependency_operations as route
from measurement.product import Input, PROFILE, LOSS, LIMITS
from .limits_example import pin
from .product_example import PROGRAM, SPACE, entry, project, write
from .scoped_review import ARCHIVE, DOCUMENT, GRAMMAR
from .scoped_package import EDITION
from . import foundation, identities, reviewed_bodies

OWNER = "synthetic-interval-lab"
ACTION = "lab-duration-range"
DURATION = "dfd5dfd44f624382ad9b16d57b61d02d"
PREREQUISITES = """
d4e0cdac9e5d427a89481a5521905b06 1348cae11c8d445abccdbb33d57c728d
1cf693ff273945cdbb8770532c4241e7 2b5a07175ec7437d9869f0ecd656690a
331e577b6bfb4a0197e188fbafb4779e 3657a9c05af541459e45cafc1224d71f
6c24bf849cd147b39e5e857675de0490 4e8a84fcd9c84fbfa35b74a2b91c984e
84ed287a37b24d0ba6f60537bc6c0671 5bd27769fa3147ad998be652d9db2417
9a1e4bdda0524cf6b7e8e3f6b2c2daa0 c2742cf8fee24bad9c822082416a5af6
9238258fb6f249e0ad7766c43d504b37 c75297ddbfde49819a2ee92991860e43
dff86e71f59d48cc963fd9da4e5abb3e dcaf8e8b566f4617b6f4c7c4a9abc52e
bbaf0a40a7ed484a991e96549f5aed35
""".split() + [DURATION]


def request(archive, directory):
    if digest(archive.read_bytes()) != ARCHIVE:
        raise ValueError("different upstream artifact")
    source = Input(archive, DOCUMENT, identities.OWNER, tuple(foundation.SPACES))
    parent = dict(dataset="measurement-index", edition=EDITION, digest=DOCUMENT, owner=source.owner)
    body = dict(method="Maximum minus minimum of a nonempty complete list of recorded durations.",
                quantity="8420454265867be01210dc3a8bbb6fc43e9c0428cce1aea7970348d3cfd0f554",
                requires="One event protocol, resolution and common millisecond basis.",
                limitations="Recorded range only. No inference about physical separation.")
    link = dict(role="quantity", id=DURATION, namespace="reference", kind="reference",
                revision=3, dependency=True, external=parent)
    record = entry("range", body, [link])
    record["operations"] = {ACTION: dict(required=[pin("lab-range-meaning")], optional=[],
                                         computation=[pin("lab-range-kernel")])}
    profile = dict(profile=PROFILE, projection=LOSS, namespaces=[SPACE], owner=OWNER,
                   foundation=parent, limits=LIMITS.copy(), records={PROGRAM: record})
    doc, files = project(OWNER, profile, {PROGRAM: body})
    owner = write(directory, OWNER, doc, files)
    root = owner.sha256 + "/" + PROGRAM
    calls = {DOCUMENT + "/" + key: ["inspect"] for key in PREREQUISITES}
    calls[root] = [ACTION]
    plan = encode(dict(profile=route.PROFILE, root=root, calls=calls))
    refs = [dict(id=source.owner + "/" + key, revision=rev, sha256=sha) for key, rev, sha in (
        (reviewed_bodies.SCHEMA, 3, GRAMMAR), (reviewed_bodies.RULE, 3, reviewed_bodies.RULE_PIN),
        (foundation.FEATURE, 1, "ad28313679e8fb2717291fb6879a825af84a9f81185645ccb7182c22794c5ead"))]
    refs.extend(pin(k) for k in ("range-schema", "range-rule", "lab-range-meaning"))
    return dict(inputs=[source, owner], key=PROGRAM, operation=ACTION, plan=plan, expected=digest(plan),
                semantics={digest(encode(ref)) for ref in refs},
                computations={digest(encode(pin("lab-range-kernel")))},
                installed={(key, op): pin("fixture-" + op) for key in calls for op in calls[key]},
                raw=encode(dict(milliseconds=[3, 8, 3])), use="synthetic-scope-only")
