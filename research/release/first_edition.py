"""Build the MI-1 selection and unapproved product from immutable Git inputs."""

from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import sys

from commons_engine import digest, encode, parse
from ..selection_lab import REPO, REPOSITORY, SELECTION, require, stamp
from ..selection_projection import read
from . import candidate_kit, combined_lab as lab, combined_projection as projection, fifth
from .. import scoped_review


@dataclass(frozen=True)
class Edition:
    SOURCE: str
    RELEASE = "measurement-index-v1"
    EDITION = "1.0.0"
    FOLDER = "sces/releases/" + RELEASE + "/"
    REPORT = FOLDER + "qualification.json"
    OUTPUTS = frozenset((SELECTION, REPORT, FOLDER + "claims.json"))

    def __post_init__(self):
        require(re.fullmatch("[a-f0-9]{40}", self.SOURCE), "full source commit required")

    def choice(self, keys, evaluated):
        return dict(dataset="measurement-index", release=self.RELEASE, dataset_version=self.EDITION,
                    schema_version="1.0", source_commit=self.SOURCE, research_cutoff=fifth.CUTOFF,
                    evaluated_at=evaluated,
                    scope="MI-1 measurement principles, specification, bounded reference methods and recorded structure.",
                    limitations=["Scientific discovery closed at " + lab.EDITION_LIMIT + ".",
                                 "Only mi-structural-map uses the later implementation cutoff.",
                                 "Use each claim only within its retained roles and stated conditions.",
                                 "Recorded structure supplies no justification for discretionary choices."],
                    exclusions=["No downstream evidence, actual instrument validation or decision preferences.",
                                "No grant of operational use or permission to redistribute."],
                    claims=[dict(kind=k, id=name, revision=rev) for k, name, rev in sorted(keys)])


def git(root, *args, data=None):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root, input=data)


def tree(root, commit):
    require(re.fullmatch("[a-f0-9]{40}", commit) and
            git(root, "cat-file", "-t", commit).strip() == b"commit", "full commit required")
    result = {}
    for line in git(root, "ls-tree", "-rz", commit).split(b"\0")[:-1]:
        meta, name = line.decode().split("\t", 1)
        require(meta.startswith("100644 blob ") and re.fullmatch(r"[A-Za-z0-9_./-]+", name),
                "unexpected tree entry " + name)
        result[name] = meta.split()[2]
    return result


def transition(before, after):
    require(not Edition.OUTPUTS.intersection(before) and after.keys() - before.keys() == Edition.OUTPUTS
            and all(after.get(k) == v for k, v in before.items()), "candidate must add only selection outputs")


def custody(root, source, head):
    require(root == root.resolve() and Path(git(root, "rev-parse", "--show-toplevel").decode().strip()) == root,
            "use the checkout root")
    require(not git(root, "remote") and git(root, "rev-parse", "HEAD").decode().strip() == head
            and git(root, "rev-parse", "--abbrev-ref", "HEAD").strip() == b"HEAD",
            "expected detached offline checkout")
    before = tree(root, source)
    require("research/release/first_edition.py" in before and not Edition.OUTPUTS.intersection(before),
            "unselected source including build recipe required")
    current = before
    if head != source:
        git(root, "merge-base", "--is-ancestor", source, head)
        current = tree(root, head)
        transition(before, current)
    require(not git(root, "status", "--porcelain") and not git(root, "ls-files", "--others"),
            "unexpected working files")
    for name in current:
        path = root / name
        require(path.is_file() and not path.is_symlink() and path.resolve() == path,
                "indirect source input " + name)
    actual = git(root, "hash-object", "--no-filters", "--stdin-paths",
                 data="".join(k + "\n" for k in current).encode()).decode().splitlines()
    require(actual == list(current.values()), "checkout bytes differ from commit")
    return digest(encode(current))


def validator(policy, source, write=False):
    lab.load_policy(policy)
    args = [sys.executable, "-I", "-B", str(policy / "tools/sces/validate.py"),
            "--repo", str(REPO), "--repository", REPOSITORY, "--base", source]
    subprocess.run(args + (["--write-build"] if write else []), check=True)


def prepare(target, policy, archive):
    """Only in an unselected disposable clone. No commit, activation or publication."""
    tree_pin = custody(REPO, target.SOURCE, target.SOURCE)
    ancestor = archive.read_bytes()
    require(digest(ancestor) == scoped_review.ARCHIVE, "unexpected inspection input")
    sces = lab.load_policy(policy)
    registry, choices = fifth.population(REPO, sces, ancestor)
    selection = target.choice(choices, stamp())
    registry.schema_check("selection", selection, SELECTION)
    with (REPO / SELECTION).open("xb") as stream:
        stream.write(sces.canonical(selection))
    validator(policy, target.SOURCE, write=True)
    validator(policy, target.SOURCE)
    pin = digest(read(REPO, target.REPORT))
    projection.selection(REPO, pin, ancestor, target)
    print("prepared", tree_pin, pin)


def build(target, head, pin, policy, engine, interpretation, archive, output):
    require(head != target.SOURCE and re.fullmatch("[a-f0-9]{64}", pin),
            "separate candidate and external report pin required")
    tree_pin = custody(REPO, target.SOURCE, head)
    require(digest(read(REPO, target.REPORT)) == pin, "unexpected report")
    validator(policy, target.SOURCE)
    projection.run(REPO, engine, interpretation, archive, output, pin, target)
    require(tree_pin == custody(REPO, target.SOURCE, head), "changed build input")
    files = {name: digest(read(output, name)) for name in
             ("foundation.zip", "library.zip", "cases.json", "routing.json")}
    routing = parse(read(output, "routing.json"))
    require(routing["archive"] == files["foundation.zip"] and routing["library"] == files["library.zip"]
            and routing["common"]["report_sha256"] == pin and routing["approval"] is None,
            "mismatched outputs")
    manifest = encode(dict(source=target.SOURCE, candidate=head, tracked_blobs=tree_pin,
                           selection={k: digest(read(REPO, k)) for k in target.OUTPUTS},
                           files=files, document=routing["knowledge"], approval=None))
    with (output / "candidate.json").open("xb") as stream:
        stream.write(manifest)
    kit = candidate_kit.assemble(REPO, output, target, head, manifest, pin)
    require(kit == candidate_kit.assemble(REPO, output, target, head, manifest, pin)
            and custody(REPO, target.SOURCE, head) == tree_pin, "different kit or checkout")
    with (output / "consumer.zip").open("xb") as stream:
        stream.write(kit)
    print("consumer", digest(kit))
    print("built", digest(manifest))


if __name__ == "__main__":
    action, source, *arguments = sys.argv[1:]
    target = Edition(source)
    if action == "prepare":
        prepare(target, *(Path(a).resolve() for a in arguments))
    elif action == "build":
        build(target, *arguments[:2], *(Path(a).resolve() for a in arguments[2:]))
    else:
        raise ValueError("expected prepare or build")
