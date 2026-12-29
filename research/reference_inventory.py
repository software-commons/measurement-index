"""Check the declared first collection independently of the public reader."""

from pathlib import Path
import json

from commons_engine import digest, encode, parse
from measurement.definition import inspect
from .ledger import rows
from .packet import path

ROOT = Path(__file__).resolve().parents[1]


def inventory(root=ROOT):
    folder = root / "registry/candidates/reference"
    expected = list(rows(root / "research", "references.psv",
                         "key premises operations settings challenge"))
    ids = {r["key"] for r in expected}
    if (len(expected) != len(ids) or len(ids) != 7 or
            {p.name for p in folder.iterdir()} != {k + ".json" for k in ids}):
        raise ValueError("reference inventory mismatch")

    def resolve(key, revision):
        return (root / path(dict(kind="claim", id=key, revision=revision))).read_bytes()

    result = {}
    for row in expected:
        key = row["key"]
        raw = (folder / (key + ".json")).read_bytes()
        report = inspect(raw, digest(encode(parse(raw))), owner="software-commons/measurement-index",
                         namespace="reference", resolve=resolve)
        doc = report["definition"]
        if (doc["id"] != key or doc["operations"] != row["operations"].split()
                or report["unresolved"]):
            raise ValueError("inconsistent reference " + key)
        result[key] = dict(revision=doc["revision"], sha256=report["sha256"],
                           operations=doc["operations"], evidence=doc["evidence"],
                           admission=report["admission"])
    return result


if __name__ == "__main__":
    print(json.dumps(inventory(), sort_keys=True, indent=2))
