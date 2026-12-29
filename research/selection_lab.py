"""Create an isolated local SCES rehearsal from a fixed, unselected source."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic

from .check_eligibility import BUNDLE, EDITION_LIMIT, edition_report, load_policy, require_editions

REPO = Path(__file__).resolve().parents[1]
SOURCE = "b71d3d5cdc4644060b8e86d856e8cd270937633b"
REPOSITORY = "software-commons/measurement-index"
RELEASE = "mi-local-rehearsal"
EDITION = "1.0.0-rehearsal.1"
SELECTION = "sces/publication.json"
REPORT = "sces/releases/" + RELEASE + "/qualification.json"
CLAIMS = "sces/releases/" + RELEASE + "/claims.json"
RESOLUTION = "78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09"


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def prepare(root):
    require(not root.resolve().is_relative_to(REPO) and not root.exists(), "new external directory required")
    root.mkdir()
    git(root, "init", "--quiet")
    git(root, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", str(REPO), SOURCE)
    git(root, "checkout", "--quiet", "--detach", SOURCE)
    require(git(root, "rev-parse", "--show-toplevel") == root.as_posix()
            and git(root, "rev-parse", "HEAD") == SOURCE and not git(root, "remote")
            and not git(root, "status", "--porcelain") and not (root / SELECTION).exists(),
            "unexpected source tree")


def select(root, policy, resolution):
    reg = policy.Registry(root, BUNDLE, datetime.now(timezone.utc), repository=REPOSITORY)
    keys = sorted(k for k, path in reg.record_paths.items() if path in resolution["claims"])
    require(len(keys) == len(resolution["claims"]) == 218, "different selection population")
    require_editions(edition_report(reg, keys), keys)
    choice = dict(dataset="measurement-index", release=RELEASE, dataset_version=EDITION,
                  schema_version="1.0", source_commit=SOURCE, research_cutoff=EDITION_LIMIT,
                  evaluated_at=stamp(), scope="MI-1 isolated local selection and withdrawal rehearsal.",
                  limitations=["Unpublished. All scoped use restrictions apply. No operational authority."],
                  exclusions=["No downstream results, approvals or actual instrument validation."],
                  claims=[dict(kind=k, id=name, revision=rev) for k, name, rev in keys])
    reg.schema_check("selection", choice, SELECTION)
    with (root / SELECTION).open("xb") as stream:
        stream.write(policy.canonical(choice))
    return choice


def build(root, checkout, resolution_path):
    raw = resolution_path.read_bytes()
    require(digest(raw) == RESOLUTION, "different use inventory")
    policy = load_policy(checkout)
    prepare(root)
    started = monotonic()
    selection = select(root, policy, json.loads(raw))
    print("SCES start", selection["evaluated_at"], SOURCE, flush=True)
    subprocess.run([sys.executable, "-I", "-B", str(checkout / "tools/sces/validate.py"),
                    "--repo", str(root), "--repository", REPOSITORY,
                    "--base", SOURCE, "--write-build"], check=True)
    print("SCES finish", stamp(), round(monotonic() - started, 2), digest((root / REPORT).read_bytes()))


if __name__ == "__main__":
    build(*(Path(p).resolve() for p in sys.argv[1:]))
