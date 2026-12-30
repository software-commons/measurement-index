"""Retain one disposable candidate and reproduce it in two disconnected workers."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

from ..disconnected import IMAGE, OPTIONS, PINS, WHEELS, hashes

ROOT = Path(__file__).resolve().parents[2]
WORKER = Path(__file__).with_name("offline_worker.py")
GIT = "3e35662fd5c46add561703e54031a1d8ad9df45811927689f0a51122b13be722"
POLICY = "efaa64cf272f219f03ea78433f0db3d05182d8a3"
LIMITS = [*OPTIONS, "--tmpfs=/opt/mi:rw,exec,size=96m,mode=1777"]
SELECTION = {"candidate.pack", "selection.log", "publication.json", "qualification.json",
             "claims.json", "environment.json"}
BUILT = {"foundation.zip", "library.zip", "routing.json", "cases.json", "candidate.json",
         "consumer.zip", "environment.json", "build.log", "check.log"}


def require(value, detail):
    if not value:
        raise ValueError(detail)


def pin(raw):
    return sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def pack(folder, revision, base=None):
    require(re.fullmatch("[a-f0-9]{40}", revision), "full revision required")
    revisions = revision + "\n" + ("^" + base + "\n" if base else "")
    return subprocess.check_output(["git", "--no-replace-objects", "pack-objects", "--stdout",
                                    "--threads=1", "--revs"], cwd=folder, input=revisions.encode())


def invoke(label, files, worker, names):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, raw in sorted(files.items()):
            archive.writestr(name, raw)
    raw = subprocess.check_output(["docker", "run", *LIMITS, "-i", IMAGE,
                                   "python", "-I", "-B", "-c", worker.decode(), label],
                                  input=stream.getvalue())
    with ZipFile(BytesIO(raw)) as result:
        require(sorted(result.namelist()) == sorted(names), "unexpected outputs")
        return {name: result.read(name) for name in names}


def store(folder, files):
    folder.mkdir()
    for name, data in files.items():
        with (folder / name).open("xb") as stream:
            stream.write(data)


def verify(files, config):
    env = json.loads(files["environment.json"])
    manifest = json.loads(files["candidate.json"])
    require(env["candidate"] == manifest["candidate"] == config["candidate"]
            and env["report"] == config["report"] and manifest["source"] == config["index"]
            and env["kit"] == pin(files["consumer.zip"]) and env["manifest"] == pin(files["candidate.json"])
            and manifest["approval"] is None, "wrong build identity")
    require(manifest["files"] == hashes({name: files[name] for name in
                                        ("foundation.zip", "library.zip", "routing.json", "cases.json")}),
            "product hashes")
    with ZipFile(BytesIO(files["consumer.zip"])) as archive:
        require(archive.read("candidate.json") == files["candidate.json"]
                and pin(archive.read("selection/qualification.json")) == config["report"],
                "kit binding")
        for name in manifest["files"]:
            require(archive.read(name) == files[name], "different kit member")


def prepare(source, policy, interpretation, engine, wheels, git_deb, destination):
    destination.mkdir()
    revisions = dict(index=source, interpretation=POLICY, **PINS)
    files = {name: (wheels / name).read_bytes() for name in WHEELS}
    require(hashes(files) == WHEELS, "wheel drift")
    files["git.deb"] = git_deb.read_bytes()
    require(pin(files["git.deb"]) == GIT, "git package drift")
    for name, path in dict(index=ROOT, policy=policy, interpretation=interpretation, engine=engine).items():
        files[name + ".pack"] = pack(path, revisions[name])
    worker = WORKER.read_bytes()
    files["inputs.json"] = canonical(revisions)
    files["worker.py"] = worker
    store(destination / "inputs", files)
    selection = invoke("prepare", files, worker, SELECTION)
    store(destination / "selection", selection)
    receipt = json.loads(selection["environment.json"])
    require(pin(selection["qualification.json"]) == receipt["report"], "wrong evaluation")
    record = dict(image=IMAGE, options=LIMITS, inputs=hashes(files), selection=hashes(selection),
                  driver=pin(Path(__file__).read_bytes()), source=source, candidate=receipt["candidate"],
                  report=receipt["report"], approval=None)
    raw = canonical(record)
    (destination / "retained.json").write_bytes(raw)
    print(pin(raw))


def restore(directory, expected):
    require({p.name for p in directory.iterdir()} == expected.keys(), "input inventory")
    files = {name: (directory / name).read_bytes() for name in expected}
    require(hashes(files) == expected, "retained input drift")
    return files


def rebuild(directory, trusted, destination):
    raw = (directory / "retained.json").read_bytes()
    require(pin(raw) == trusted, "unexpected retention digest")
    info = json.loads(raw)
    require(info["image"] == IMAGE and info["options"] == LIMITS and info["approval"] is None
            and info["driver"] == pin(Path(__file__).read_bytes()), "different driver")
    destination.mkdir()
    previous = None
    for label in ("first", "second"):
        files = restore(directory / "inputs", info["inputs"])
        selected = restore(directory / "selection", info["selection"])
        require(files["worker.py"] == WORKER.read_bytes() and pin(files["git.deb"]) == GIT,
                "different tools")
        config = dict(index=info["source"], candidate=info["candidate"], report=info["report"],
                      interpretation=POLICY, **PINS)
        files.update({"inputs.json": canonical(config), "candidate.pack": selected["candidate.pack"]})
        result = invoke(label, files, files["worker.py"], BUILT)
        verify(result, config)
        store(destination / label, result)
        if previous is not None:
            require(previous == result, "different clean builds")
        previous = result
    report = canonical(dict(retained=trusted, identity=info, builds=2, outputs=hashes(result),
                            checks=result["check.log"].decode(), approval=None))
    (destination / "reproduction.json").write_bytes(report)
    print(pin(report))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "prepare":
        prepare(args[0], *map(Path, args[1:]))
    elif action == "rebuild":
        rebuild(Path(args[0]), args[1], Path(args[2]))
    else:
        raise ValueError("expected prepare or rebuild")
