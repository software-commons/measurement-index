"""Check the declared first collection independently of the public reader."""

from pathlib import Path
import json
import sys

from commons_engine import digest, encode, parse
from measurement.definition import inspect
from .check_eligibility import assess, require_editions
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


def check_premises(references, eligible, editions):
    """Join an already byte-verified candidate inventory to exact SCES assessments."""
    allowed = set(eligible)
    links = {}
    for key, doc in references.items():
        claims = [("claim", item["claim"]["id"], item["claim"]["revision"])
                  for item in doc["evidence"]]
        if not claims or set(claims) - allowed:
            raise ValueError(f"ineligible reference evidence for {key}: {sorted(set(claims) - allowed)}")
        require_editions(editions, claims)
        links[key] = sorted(claims)
    return links


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("supply at most one pinned SCES checkout")
    result = inventory()
    if len(sys.argv) == 2:
        mapped = check_premises(result, *assess(ROOT, Path(sys.argv[1])))
        print(json.dumps(dict(references=result, checked=mapped, selection=None), sort_keys=True, indent=2))
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
