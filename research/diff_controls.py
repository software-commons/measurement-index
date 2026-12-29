"""Directional comparisons of isolated product closures, inspection only."""

from base64 import b64decode, b64encode
from pathlib import Path
from tempfile import TemporaryDirectory

from commons_engine import DataError, UnsupportedOperation, digest, encode, package_bytes
from measurement.product import Input
from measurement.release_diff import compare
from .composite_example import method
from .product_example import PROGRAM, SPACE, SYSTEM, edge, entry, example, project
from .series import reviewed_replay

OPS = dict(R="release-diff")
REQUESTS = "99a8faa4b6bbccd9a411b17ce7538aea12d48a8582b7e823ead138b5880b51cd"
RESULTS = "9d5f42eec867e73942868e5bb10503204ef70da03fd18bbbc33f81b11d26311f"
ORACLE = "ee6ab04f831e5d22214c893c6986d3df71e04ae5007cec50ab62428e25d70de6"


def fingerprint(value):
    return digest(encode(value))


def archive(doc, files, mandate):
    doc["attachments"] = {key: digest(raw) for key, raw in files.items()}
    return dict(owner=mandate, namespaces=[SPACE], sha256=fingerprint(doc),
                zip=b64encode(package_bytes(doc, files)).decode("ascii"))


def unpack(root, index, item):
    path = root / (str(index) + ".zip")
    path.write_bytes(b64decode(item["zip"], validate=True))
    return Input(path, item["sha256"], item["owner"], tuple(item["namespaces"]))


def execute(k, case):
    with TemporaryDirectory() as tmp:
        def side(key):
            root = Path(tmp) / key
            root.mkdir()
            return [unpack(root, i, item) for i, item in enumerate(case[key])]
        before, after = side("before"), side("after")
        try:
            return compare(before, after)
        except UnsupportedOperation as err:
            return dict(error="unsupported", reason=str(err))
        except DataError as err:
            return dict(error="invalid", reason=str(err))


def closure(k, successor):
    profile, bodies = example()
    if k == "R2":
        bodies[PROGRAM] = method()[1]
        profile["records"][PROGRAM] = entry("formula", bodies[PROGRAM], [edge(SYSTEM, "units")])
    if successor and k == "R6":
        profile["profile"] = "measurement/product/2"
    doc, files = project("units", profile, bodies)
    if successor:
        if k in ("R2", "R3", "R5", "R6"):
            doc["edition"] = "0.1.1"
        if k == "R2":
            doc["records"][0]["label"] = "revised"
        elif k == "R3":
            doc["evidence"]["fixture"]["locator"] = "research/alternate.py"
        elif k == "R5":
            doc["records"][0]["facts"]["body_sha256"]["value"] = "0" * 64
        elif k == "R8":
            doc["coverage"]["scope"] = "Revised synthetic scope"
    owner = "formula-publisher"
    base = archive(doc, files, owner if successor and k == "R7" else profile["owner"])
    if k not in ("R1", "R4", "R7"):
        return [base]
    parent = dict(dataset="units", edition=doc["edition"], digest=base["sha256"],
                  owner=profile["owner"])
    product = archive(*project("formulas", *example(parent, owner)), owner)
    return [product] if successor and k == "R4" else [base, product]


def request(k):
    return dict(before=closure(k, False), after=closure(k, True))


def report():
    return reviewed_replay("diff", ORACLE, OPS, request, execute, REQUESTS, RESULTS, fingerprint)
