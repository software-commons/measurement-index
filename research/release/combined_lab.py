"""Detached SCES rehearsal for the scientific and structural populations together."""

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

from commons_engine import digest, parse
from ..check_eligibility import BUNDLE, EDITION_LIMIT, edition_report, load_policy, require_editions
from ..obligation_review import read_bodies
from ..selection_lab import REPO, REPOSITORY, SELECTION, git, require, stamp
from .registry_epochs import CLAIM, MANIFEST, inventory, partition_four as partition
from .structure_reconstruction import SOURCE as MAP_COMMIT, SUBJECT

SOURCE = "4ad97537b5922c5293682274a81641e8ec163481"
RELEASE = "mi-combined-rehearsal"
EDITION = "1.0.0-rehearsal.4"
FOLDER = "sces/releases/" + RELEASE + "/"
REPORT = FOLDER + "qualification.json"
STRUCTURE_LIMIT = "2026-12-29T22:58:43Z"


def prepare(root):
    require(not root.is_relative_to(REPO) and not root.exists(), "new external directory required")
    root.mkdir()
    git(root, "init", "--quiet")
    git(root, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", str(REPO), SOURCE)
    git(root, "checkout", "--quiet", "--detach", SOURCE)
    require(git(root, "rev-parse", "--show-toplevel") == root.as_posix()
            and git(root, "rev-parse", "HEAD") == SOURCE and not git(root, "remote")
            and not git(root, "status", "--porcelain") and not (root / SELECTION).exists(),
            "unexpected evidence source")


def choice(keys, evaluated):
    return dict(dataset="measurement-index", release=RELEASE, dataset_version=EDITION,
                schema_version="1.0", source_commit=SOURCE, research_cutoff=STRUCTURE_LIMIT,
                evaluated_at=evaluated, scope="Local rehearsal of MI-1 and one implementation inventory.",
                limitations=["Scientific discovery closed at " + EDITION_LIMIT + ".",
                             "Only mi-structural-map uses the later implementation cutoff.",
                             "All scoped limitations remain. No publication or authority."],
                exclusions=["No downstream results or validation of real instruments."],
                claims=[dict(kind=k, id=name, revision=rev) for k, name, rev in sorted(keys)])


def population(root, policy, ancestor):
    partition(inventory(root))
    spec = read_bodies(ancestor)["specification"]
    reg = policy.Registry(root, BUNDLE, datetime.now(timezone.utc), repository=REPOSITORY)
    science = {k for k, path in reg.record_paths.items() if path in spec["bindings"]}
    require(len(science) == len(spec["bindings"]) == 218 and CLAIM not in science, "scientific scope")
    require_editions(edition_report(reg, science), science)
    require(reg.records[CLAIM]["scope"]["commit"] == MAP_COMMIT
            and reg.records[CLAIM]["value"] == digest((root / MANIFEST).read_bytes()) == SUBJECT,
            "implementation scope")
    reg.check_eligibility(CLAIM, reg.now)
    return reg, science | {CLAIM}


def select(root, policy, ancestor):
    reg, keys = population(root, policy, ancestor)
    selection = choice(keys, stamp())
    reg.schema_check("selection", selection, SELECTION)
    with (root / SELECTION).open("xb") as stream:
        stream.write(policy.canonical(selection))


def build(root, checkout, archive):
    policy = load_policy(checkout)
    prepare(root)
    select(root, policy, archive.read_bytes())
    args = [sys.executable, "-I", "-B", str(checkout / "tools/sces/validate.py"),
            "--repo", str(root), "--repository", REPOSITORY, "--base", SOURCE]
    subprocess.run([*args, "--write-build"], check=True)
    subprocess.run(args, check=True)
    report = (root / REPORT).read_bytes()
    print(digest(report), parse(report)["coverage"])


if __name__ == "__main__":
    build(*(Path(a).resolve() for a in sys.argv[1:]))
