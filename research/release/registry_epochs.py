"""Check both registry populations before reconstructing the offline inspection inputs."""

from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys

from commons_engine import digest, encode, parse
from ..check_eligibility import BUNDLE, load_policy
from ..ledger import ROOT
from ..packet import encode as pretty
from .structure_reconstruction import OWNER, SUBJECT

BASE = ROOT.parent
INSPECTION = "5df3e6097bad7b67b0085ff5eab59036a657c7d7ed8a5f23ef85fa756e0c43ec"
EXTENSION = "487ae73d9329bbf0f24017ab7ac5495a00a0a51c3fba14c22e66baf892820ea7"
CURRENT = "a30f2741eef89782abf0d53474259e3ed9806e228403953ffdaa2e3683d3ec63"
TESTS = "2f7437730c42a50bff3994bdc7c5922706891b7fe70cf98b98e80cf7be42bae1"
CLAIM = ("claim", "mi-structural-map", 1)
MANIFEST = "sces/artifacts/structural/mi-projection-four.json"
ADDITIONS = {
    MANIFEST,
    "sces/artifacts/structural/mi-structural-map-replay.json",
    "sces/artifacts/inspections/mi-structural-map-research.jsonl",
    "sces/artifacts/inspections/mi-structural-map-review.jsonl",
    "sces/records/claim/mi-structural-map--1.json",
    "sces/records/dependency/mi-structural-map-inventory--1.json",
    "sces/records/disposition/mi-structural-map--1.json",
    "sces/records/source/mi-projection-four--1.json",
    "sces/records/verification/mi-structural-map-research--1.json",
    "sces/records/verification/mi-structural-map-review--1.json",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inventory(root):
    result = {}
    folder = root / "sces"
    for path in [folder, *folder.rglob("*")]:
        require(path.resolve(strict=True) == path.absolute() and not path.is_symlink(),
                "indirect registry input")
        if path.is_dir():
            continue
        require(path.is_file(), "irregular registry input")
        result[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return result


def partition_four(files):
    previous = {k: v for k, v in files.items() if k not in ADDITIONS}
    supplement = {k: v for k, v in files.items() if k in ADDITIONS}
    require(digest(encode(previous)) == INSPECTION, "historical registry drift")
    require(supplement.keys() == ADDITIONS and supplement[MANIFEST] == SUBJECT
            and digest(pretty(supplement)) == EXTENSION, "structural evidence drift")
    require(digest(encode(files)) == CURRENT, "current registry drift")
    return previous


def partition(files):
    from . import fifth
    original = fifth.previous(files)
    return partition_four(original)


def coverage(root=BASE):
    files = inventory(root)
    from . import fifth
    previous = partition(files)
    files = fifth.previous(files)
    pointer = parse((root / "registry/coverage/current.json").read_bytes())
    require(pointer["path"] == "snapshots/985acbb16f2a78351218ae1d9638c12d14b22b4e10b4359b8130b7a0e6f0d9ec.json",
            "wrong predecessor path")
    original = (root / "registry/coverage" / pointer["path"]).read_bytes()
    require(digest(original) == pointer["sha256"] and parse(original)["evidence"]["registry"] == INSPECTION,
            "different discovery snapshot")
    def count(prefix):
        return sum(name.startswith("sces/records/" + prefix + "/") for name in files)
    return dict(discovery=pointer["sha256"], discovery_registry=INSPECTION,
                discovery_files=len(previous), implementation_cutoff="2026-12-29T22:58:43Z",
                implementation_claim="sces/records/claim/mi-structural-map--1.json",
                implementation_files={name: files[name] for name in sorted(ADDITIONS)},
                registry=CURRENT, files=len(files), claim_revisions=count("claim"),
                disposition_events=count("disposition"), source_revisions=count("source"),
                selection=None, scope="development registry, descriptive implementation supplement")


def verify_current(policy):
    before = inventory(BASE)
    require((BASE / "registry/coverage/implementation.json").read_bytes() == pretty(coverage()),
            "implementation coverage mismatch")
    module = load_policy(policy)
    now = datetime.now(timezone.utc)
    registry = module.Registry(BASE, BUNDLE, now, repository=OWNER)
    from . import fifth
    for name in (*fifth.words.NAMES, fifth.CLAIM[1]):
        registry.check_eligibility(("claim", name, 2), now)
        require(registry.dispositions[("claim", name, 1)]["evidence"] == "superseded",
                "previous claim still active")
    claim = registry.records[fifth.CLAIM]
    require(claim["scope"]["target"] == claim["value"] == fifth.words.STRUCTURE
            and claim["predicate"] == "identity-boundary" and claim["category"] == "descriptive",
            "different structural claim")
    require(inventory(BASE) == before, "registry changed during validation")
    print("Registry validated. Structural claim eligible for scope review. No publication.")


def materialize(output):
    """Make a new historical view. Never change a checkout or its active registry."""
    output = output.resolve()
    require(not output.is_relative_to(BASE.resolve()), "external inspection directory required")
    before = inventory(BASE)
    previous = partition(before)
    tests = BASE / "tests/inspection"
    modules = {p.stem[5:]: digest(p.read_bytes()) for p in tests.glob("test_*.py")}
    require(digest(encode(modules)) == TESTS, "inspection suite drift")
    output.mkdir()
    from .project_terms import copy_for_inspection
    copy_for_inspection(BASE, output)
    for name in ("consumer", "docs", "measurement", "registry", "research", "schemas", "tests",
                 ".github", ".gitattributes", ".gitignore", "AGENTS.md", "README.md"):
        item = BASE / name
        target = output / item.name
        if item.is_dir():
            shutil.copytree(item, target, symlinks=True)
        else:
            shutil.copyfile(item, target)
    from .domain_reader import restore
    restore(output)
    for name in previous:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BASE / name, target)
    # Restore the original test locations, including pinned research inputs.
    for name in modules:
        target = output / "tests" / ("test_" + name + ".py")
        require(not target.exists(), "test collision")
        data = (tests / target.name).read_bytes()
        require(digest(data) == modules[name], "test drift")
        target.write_bytes(data)
    require(inventory(output) == previous and inventory(BASE) == before, "inspection copy drift")


if __name__ == "__main__":
    policy, destination = map(Path, sys.argv[1:])
    verify_current(policy)
    materialize(destination)
