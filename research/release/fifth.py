"""First-edition restatements and the independently reviewed fifth inventory."""
from datetime import datetime, timezone

from commons_engine import digest, encode
from . import registry_epochs as epochs, restatement as words
from .registry_epochs import require
from ..check_eligibility import BUNDLE, edition_report, require_editions
from ..obligation_review import read_bodies
from ..selection_lab import REPOSITORY

SOURCE = "8523dbcdb303cbdc5560b31328c685b524479894"
CUTOFF = "2026-12-30T06:19:28Z"
CLAIM = ("claim", "mi-structural-map", 2)
MANIFEST = "sces/artifacts/structural/mi-projection-five.json"
CLAIM_PATH = "sces/records/claim/mi-structural-map--2.json"


CURRENT = "890cf919ae77f6a36df4e7b752fe4ef7ea171c8bf65f8db4cf08b52a28b8db3c"
EXTENSION = "7249182ff5b988519a49495d6f1f7ffe808033e3e0fb97feffe346cc4c424f73"
SUPERSESSION = "sces/records/disposition/mi-structural-map--2.json"
SELECTED = {
    MANIFEST, CLAIM_PATH,
    "sces/artifacts/structural/mi-structural-map-five-replay.json",
    "sces/artifacts/inspections/mi-structural-map-five-research.jsonl",
    "sces/artifacts/inspections/fifth-review.jsonl",
    "sces/records/verification/mi-structural-map-five-research--1.json",
    "sces/records/verification/mi-structural-map-five-review--1.json",
    "sces/records/disposition/mi-structural-map-r2--1.json",
    "sces/records/dependency/mi-structural-map-inventory--2.json",
    "sces/records/source/mi-projection-five--1.json",
}


def previous(files):
    require(digest(encode(files)) == CURRENT, "current registry drift")
    require(digest(encode({k: files[k] for k in SELECTED | {SUPERSESSION}})) == EXTENSION,
            "fifth inventory drift")
    revised = {k: v for k, v in files.items() if k not in SELECTED | {SUPERSESSION}}
    require(digest(encode(revised)) == words.REGISTRY, "wording registry drift")
    changes = additions()
    require(digest(encode({k: revised[k] for k in changes})) == words.SUPPLEMENT,
            "wording review drift")
    return {k: v for k, v in revised.items() if k not in changes}


def additions():
    files = {"sces/artifacts/inspections/" + name + ".jsonl"
             for name in ("mi-wording-fresh", "policy-wording-repeat",
                          "science-wording-fresh", "science-wording-repeat")}
    for name in words.NAMES:
        for kind, suffix, rev in (("claim", "", 2), ("dependency", "-entry", 2),
                                  ("disposition", "", 2), ("disposition", "-r2", 1),
                                  ("verification", "-wording-research", 1),
                                  ("verification", "-wording-review", 1)):
            files.add(words.record(words.ref(kind, name + suffix, rev)))
    require(len(files) == 178, "wrong wording inventory")
    return files


def revised(spec, registry):
    current, ledger = words.rebind(spec, registry, words.NAMES)
    require(digest(encode(ledger)) == words.RESOLUTION, "different occurrence map")
    return current


def population(root, policy, ancestor):
    files = epochs.inventory(root)
    epochs.partition(files)
    original = read_bodies(ancestor)["specification"]
    inputs = {p: (root / p).read_bytes() for p in files}
    spec = revised(original, inputs)
    registry = policy.Registry(root, BUNDLE, datetime.now(timezone.utc), repository=REPOSITORY)
    science = {k for k, path in registry.record_paths.items() if path in spec["bindings"]}
    require(len(science) == len(spec["bindings"]) == 218 and CLAIM not in science, "scientific scope")
    require_editions(edition_report(registry, science), science)
    require(registry.records[CLAIM]["scope"]["commit"] == SOURCE
            and registry.records[CLAIM]["value"] == files[MANIFEST] == words.STRUCTURE,
            "different fifth inventory")
    registry.check_eligibility(CLAIM, registry.now)
    return registry, science | {CLAIM}
