"""Validate the exact offline kit before running its two documented exercises."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

KIT = "ad4630502a741ff99807c19bd3d68c9dda8df33b27b24a9c37e755f20be3a25d"
UPGRADE = "686db7c10c6ba65d095e134acffb2ddff4cf4973c01b2f8c4dba059606218195"
LOOM = "ce87892687ce4de73e24fab5e32ab814393dda50bbefa5cba3b646e9ba1647fd"
TEMPLATES = {
    "research/release/external_consumer.py": "7119728c63f930dc215215ba1e3f310c57a674c56dcdb372092502ecdf00aa65",
    "research/release/owner_upgrade.py": "ea981a20117d3c0358a22c3ebace111de14fcfb8b997a25df1726ca8795302a5",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def validate(root, expected):
    actual = {p.relative_to(root).as_posix(): digest(p.read_bytes())
              for p in root.rglob("*") if p.is_file()}
    check(actual == expected, "changed member inventory")
    for page in root.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if link.startswith(("#", "https://", "http://")):
                continue
            target = (page.parent / link.partition("#")[0]).resolve()
            check(target.is_relative_to(root) and target.is_file(), str(page) + " -> " + link)


def check_domain(root):
    path = root / "domain.zip"
    check(digest(path.read_bytes()) == "00ff05123d77dd96d68a48959ac40bc8a1c0da86a6179a2ed3969df4e34ae2ed",
          "wrong domain installation")
    with ZipFile(path) as reader:
        metadata = json.loads(reader.read("domain.json"))
        check(metadata["predecessor"] == digest((root / "library.zip").read_bytes())
              and metadata["approval"] is None and metadata["files"] ==
              {n: digest(reader.read(n)) for n in reader.namelist() if n != "domain.json"},
              "wrong domain reader inventory")
    subprocess.run([sys.executable, "-I", "-B", "-S", "-c", """
import sys
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1])
from measurement import covariance
from commons_engine import UnsupportedOperation, DataError, digest, encode
from measurement.units import PROFILE as units
from measurement.exact import render
assert covariance.__file__.startswith(sys.argv[1])
system = encode(dict(profile=units, edges=[], units={"s": dict(kind="time", basis="synthetic",
                dimension={"time":render(F(1))}, origin="absolute")}))
ref = dict(id="synthetic", revision=1, sha256="a"*64)
axes = dict.fromkeys("xyz", "s")
def row(items):
    return {key:dict(units=["s","s"], value=render(F(v))) if v is not None
            else dict(missing="absent") for key,v in zip(axes,items,strict=True)}
def exercise(a,c):
    raw = encode(dict(profile=covariance.PROFILE, system=digest(system), inputs=axes,
        outputs={"out":"s"}, linear={"out":row([1,0,0])}, model_evidence=ref,
        covariance_evidence=ref, covariance=dict(x=row([1,c,0]), y=row([c,a,0]), z=row([0,0,None]))))
    return covariance.propagate(raw, digest(raw), system)
accepted = exercise(2**4094-1, F(1,2))
assert accepted["status"] == "insufficient" and "covariance" not in accepted
assert accepted["gaps"] == {"/covariance/z/z":"absent"}
for a,c,error in [(2**4094,F(1,2),UnsupportedOperation),(F(1,4),2**2047,UnsupportedOperation),
                  (F(1,4),2**2047-1,DataError)]:
    try:
        exercise(a,c)
    except error as exc:
        assert ("integer-bits" if error is UnsupportedOperation else "impossible covariance pair") in str(exc)
    else:
        raise ValueError("unbounded pair")
for n in [2**4094 - 1, 2**4094]:
    meter = covariance.Arithmetic()
    try:
        covariance._validate([[F(1), F(1,2), None], [F(1,2), F(n), None], [None]*3], meter)
    except UnsupportedOperation as exc:
        assert n == 2**4094 and str(exc) == "integer-bits"
    else:
        assert n < 2**4094
    assert meter.used == 3
""", str(path.resolve())], check=True)


def candidate_inputs(root, manifest, pin, tree=None):
    raw = (root / "candidate.json").read_bytes()
    check(digest(raw) == pin == manifest["manifest"], "candidate manifest mismatch")
    candidate = json.loads(raw)
    check(all(candidate[k] == manifest[k] for k in ("source", "document", "approval")),
          "wrong candidate")
    if tree is None:
        check(candidate["candidate"] == manifest["candidate"] != candidate["source"], "wrong event")
    else:
        check(re.fullmatch("[a-f0-9]{64}", tree) and tree != "0"*64
              and candidate["tracked_blobs"] == manifest["tracked_blobs"] == tree
              and "candidate" not in candidate and "candidate" not in manifest, "wrong file map")
    for name, sha in candidate["files"].items():
        check(manifest["files"][name] == sha, "wrong product " + name)
    for name, sha in candidate["selection"].items():
        check(manifest["files"]["selection/" + Path(name).name] == sha, "wrong selection " + name)
    folder = "sces/releases/measurement-index-v1/"
    check(candidate["selection"].keys() ==
          {"sces/publication.json", folder + "claims.json", folder + "qualification.json"}
          and candidate["files"].keys() == {"foundation.zip", "library.zip", "routing.json", "cases.json"}
          and manifest["templates"] == TEMPLATES, "incomplete candidate")
    report = (root / "selection/qualification.json").read_bytes()
    evaluation = json.loads(report)
    check(digest(report) == manifest["report"] and evaluation["source_commit"] == candidate["source"]
          and evaluation["selection_sha256"] == candidate["selection"]["sces/publication.json"]
          and evaluation["artifacts"] == [dict(path=folder + "claims.json",
                                               sha256=candidate["selection"][folder + "claims.json"])]
          and evaluation["synthetic"] is False and evaluation["dataset_version"] == "1.0.0",
          "wrong report")
    with ZipFile(root / "foundation.zip") as data:
        knowledge = data.read("knowledge.json")
    doc = json.loads(knowledge)
    check(digest(knowledge) == candidate["document"] and doc["edition"] == "1.0.0"
          and doc["source"] == candidate["source"],
          "wrong edition")
    for name, expected in manifest["templates"].items():
        template = (root / "reading" / name).read_bytes()
        for current, original in (
                (candidate["document"], "193a77eb28c8aec7dd0461bbf7d5ae2c52659a26b9d427a0f3538a6438167648"),
                (candidate["files"]["foundation.zip"], "a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87")):
            check(template.count(current.encode()) == 1, "example binding")
            template = template.replace(current.encode(), original.encode())
        template = template.replace(b'edition="1.0.0"', b'edition="1.0.0-rehearsal.4"')
        if name.endswith("/owner_upgrade.py"):
            target = b'    reject(bad, issue(bad, 4), "wrong target")\n    pin = issue(path, 5)'
            check(template.count(target) == 1, "wrong publisher target")
            template = template.replace(target, b"    pin = issue(path, 4)")
        check(digest(template) == expected, "example logic drift")


def replay(raw, root, kit_pin=KIT, candidate_pin=None, tree=None):
    check(digest(raw) == kit_pin, "different companion")
    current = candidate_pin is not None
    with ZipFile(BytesIO(raw)) as archive:
        names = archive.namelist()
        terms = set(names) & {"LICENSE", "NOTICE"}
        check(not terms or (current and "LICENSE" in terms), "unexpected project terms")
        check(len(names) == len(set(names)) == (252 + len(terms) if current else 246), "unexpected files")
        for name in terms:
            check(archive.read(name).strip(), "empty project terms")
        index = archive.read("inventory.json")
        manifest = json.loads(index)
        stage = "distribution" if tree is not None else ("candidate" if current else "pre-seal")
        check(manifest["approval"] is None and manifest["stage"] == stage, "approval drift")
        expected = manifest["files"] | {"inventory.json": digest(index)}
        check(set(names) == expected.keys(), "unexpected member")
        archive.extractall(root)
    validate(root, expected)
    if current:
        candidate_inputs(root, manifest, candidate_pin, tree)
        check_domain(root)
    with ZipFile(root / ("domain.zip" if current else "library.zip")) as library:
        for item in library.namelist():
            if item.endswith(".md"):
                check((root / "reading" / item).read_bytes() == library.read(item), "guide drift")
            if item in ("commons_engine/LICENSE", "commons_engine/NOTICE"):
                check((root / item).read_bytes() == library.read(item), "credit drift")
    for item in manifest["guides"]["local_additions"]:
        check((root / "reading" / item).is_file(), "missing local source " + item)
    commands = re.findall(r"^python -I -B -S (.+)$", (root / "README.md").read_text(
        encoding="utf-8"), re.MULTILINE)
    check(commands == ["reading/research/release/external_consumer.py library.zip foundation.zip",
                       "reading/research/release/owner_upgrade.py ."], "unexpected instructions")
    outputs = []
    for command in commands:
        outputs.append(subprocess.check_output([sys.executable, "-I", "-B", "-S", *command.split()],
                                               cwd=root))
        validate(root, expected)
    lines = outputs[0].decode().splitlines()
    identity = "[0-9a-f]{64}" if current else LOOM
    check(any(re.fullmatch(r"loom-sampler 1\.0\.0 " + identity +
                           " lookup unqualified, approved discovery empty", line) for line in lines)
          and "conditional unverified balance 26/7 repeats" in lines, "loom result")
    if current:
        upgrade = json.loads(outputs[1])
        check(upgrade["foundation"] == manifest["document"] and upgrade["addresses"] == 21
              and upgrade["approval"] is None and upgrade["scope"] == "inspection-only", "candidate upgrade")
        print("examples", *(digest(data) for data in outputs))
    else:
        check(digest(outputs[1]) == UPGRADE, "owner upgrade")
    print("Verified offline reading links, member inventory, both examples and unchanged files.")


if __name__ == "__main__":
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    with TemporaryDirectory() as temp:
        check(len(sys.argv) in (2, 4, 5), "expected historical kit, event pins or distribution pins and tree")
        replay(Path(sys.argv[1]).read_bytes(), Path(temp).resolve(), *sys.argv[2:])
