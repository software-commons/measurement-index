"""Validate both registry periods without moving the investigation cutoff."""

from pathlib import Path
import sys

from commons_engine import digest, encode
from .release import registry_epochs as epochs
from .release import domain_reader, fifth
from .release.first_edition import Edition, require
from .shadow_graph import inventory
from .selection_parity import run


def expected_view(manifest):
    require(Edition.OUTPUTS <= manifest.keys(), "missing selection outputs")
    registry = {k: v for k, v in manifest.items()
                if k.startswith("sces/") and k not in Edition.OUTPUTS and v != "directory"}
    previous = epochs.partition(registry)
    expected = {k: v for k, v in manifest.items() if not k.startswith("sces/")}
    expected.update(previous)
    for name, value in domain_reader.LEGACY.items():
        require(manifest.get(name) == domain_reader.CURRENT[name]
                and manifest.get(domain_reader.historical(name)) == value, "reader correction drift")
        expected[name] = value
    for name in previous:
        for parent in Path(name).parents:
            if parent != Path("."):
                expected[parent.as_posix() + "/"] = "directory"
    prefix = "tests/inspection/test_"
    modules = {k[len(prefix):-3]: v for k, v in manifest.items()
               if k.startswith(prefix) and k.endswith(".py") and "/" not in k[len(prefix):]}
    require(digest(encode(modules)) == epochs.TESTS, "inspection test changes")
    for name, value in modules.items():
        target = "tests/test_" + name + ".py"
        require(target not in manifest, "test collision")
        expected[target] = value
    return expected


def reconcile(manifest, inspection):
    view = inventory(inspection)
    require(view == expected_view(manifest), "different inspection view")
    return view, dict(root=str(inspection), manifest=digest(encode(view)),
                      candidate=digest(encode(manifest)), discovery=epochs.INSPECTION,
                      implementation=fifth.EXTENSION, registry=fifth.CURRENT)


def investigation_period(result, keys, editions):
    """Replay original decisions without giving retired claims present eligibility."""
    old = {("claim", name, 1) for name in fifth.words.NAMES}
    new = {("claim", name, 2) for name in fifth.words.NAMES}
    current = set(result["eligible"])
    require(set(keys) - current == old and current - set(keys) == new | {fifth.CLAIM},
            "unexpected registry eligibility change")
    for build in result["builds"]:
        chosen = {(r["kind"], r["id"], r["revision"]) for r in build["claims"]}
        require(new <= chosen <= current and not chosen & old, "unresolved wording changes")
    return dict(eligible=keys, editions=editions, checks=[], coverage=result["coverage"],
                registry=epochs.INSPECTION, authority=None)


def supplement(result):
    key = fifth.CLAIM
    require(key in result["eligible"] and len(result["builds"]) == 2, "structural eligibility")
    ref = dict(zip(("kind", "id", "revision"), key))
    for build in result["builds"]:
        require(len(build["claims"]) == 219 and build["claims"].count(ref) == 1,
                "structural selection")
    return dict(claim=ref, files=sorted(fifth.SELECTED), subject=fifth.words.STRUCTURE,
                scope="descriptive implementation supplement")


if __name__ == "__main__":
    root, policy, base, pin, inspection, destination = sys.argv[1:]
    inspection = Path(inspection).resolve(strict=True)
    destination = Path(destination).resolve()
    require(not destination.is_relative_to(inspection), "external logs required")
    run(Path(root), Path(policy), base, pin, destination, inspection=inspection)
