"""In-container steps. Invoked by the project driver on retained inputs only."""

import io
import json
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile


def run(*command, cwd=None, data=None):
    return subprocess.check_output(command, cwd=cwd, input=data)


def unpack(folder, revision, *packs):
    run("git", "init", "-q", folder)
    for name in packs:
        run("git", "index-pack", "--stdin", cwd=folder, data=Path(name).read_bytes())
    run("git", "checkout", "-q", "--detach", revision, cwd=folder)


def marker(raw, label, count):
    row, = [line.split()[1:] for line in raw.decode().splitlines() if line.startswith(label + " ")]
    if len(row) != count:
        raise ValueError(label)
    return row


def main():
    root = Path("/tmp") / sys.argv[1]
    root.mkdir()
    os.chdir(root)
    with ZipFile(io.BytesIO(sys.stdin.buffer.read())) as bundle:
        for name in bundle.namelist():
            if Path(name).name != name:
                raise ValueError(name)
            Path(name).write_bytes(bundle.read(name))
    config = json.loads(Path("inputs.json").read_bytes())
    os.environ.update(LC_ALL="C.UTF-8", TZ="UTC", PYTHONHASHSEED="0", HOME=str(root),
                      GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
    git_home = "/opt/mi/git/usr"
    run("dpkg-deb", "-x", "git.deb", "/opt/mi/git")
    os.environ.update(PATH=git_home + "/bin:" + os.environ["PATH"],
                      GIT_EXEC_PATH=git_home + "/lib/git-core",
                      GIT_TEMPLATE_DIR=git_home + "/share/git-core/templates")
    source = config["index"]
    for name in ("index", "engine", "policy", "interpretation"):
        unpack(name, config[name], name + ".pack")
    run(sys.executable, "-I", "-B", "-m", "venv", "--without-pip", "venv")
    python = str(root / "venv/bin/python")
    site = Path(run(python, "-I", "-B", "-c", "import site;print(site.getsitepackages()[0])").decode().strip())
    run(sys.executable, "-I", "-B", "-m", "pip", "install", "--disable-pip-version-check",
        "--no-index", "--no-compile", "--no-cache-dir", "--no-deps", "--target", str(site),
        *map(str, sorted(root.glob("*.whl"))))
    (site / "engine.pth").write_text(str(root / "engine") + "\n")
    policy = str(root / "policy")
    ancestor = str(root / "inspection.zip")
    run(python, "-B", "-m", "research.release.registry_epochs", policy, str(root / "view"), cwd="index")
    run(python, "-B", "-m", "research.scoped_package", policy, ancestor,
        str(root / "previous.zip"), cwd="view")
    cli = [python, "-B", "-m", "research.release.first_edition"]
    receipt = dict(git=run("git", "--version").decode().strip(), python=sys.version,
                   locale=os.environ["LC_ALL"], timezone=os.environ["TZ"], hash_seed="0",
                   pip=run(sys.executable, "-I", "-B", "-m", "pip", "--version").decode().strip())
    if "candidate" not in config:
        result = run(*cli, "prepare", source, policy, ancestor, cwd="index")
        tree, report = marker(result, "prepared", 2)
        run("git", "add", "--", "sces/publication.json", "sces/releases/measurement-index-v1", cwd="index")
        run("git", "-c", "user.name=Offline rehearsal", "-c", "user.email=offline@example.invalid",
            "commit", "-q", "--no-gpg-sign", "-m", "Detached pre-seal verification only", cwd="index")
        head = run("git", "rev-parse", "HEAD", cwd="index").decode().strip()
        delta = run("git", "pack-objects", "--stdout", "--threads=1", "--revs", cwd="index",
                    data=(head + "\n^" + source + "\n").encode())
        receipt.update(candidate=head, report=report, source_tree=tree)
        outputs = {"candidate.pack": delta, "selection.log": result}
        for name in ("publication.json", "releases/measurement-index-v1/qualification.json",
                     "releases/measurement-index-v1/claims.json"):
            outputs[Path(name).name] = (root / "index/sces" / name).read_bytes()
    else:
        head = config["candidate"]
        unpack("selected", head, "index.pack", "candidate.pack")
        result = run(*cli, "build", source, head, config["report"], policy, str(root / "engine"),
                     str(root / "interpretation"), ancestor, str(root / "output"), cwd="selected")
        kit, = marker(result, "consumer", 1)
        manifest, = marker(result, "built", 1)
        check = run(python, "-I", "-B", "-S", "research/release/companion_check.py",
                    str(root / "output/consumer.zip"), kit, manifest, cwd="selected")
        receipt.update(candidate=head, report=config["report"], kit=kit, manifest=manifest)
        outputs = {p.name: p.read_bytes() for p in (root / "output").iterdir()}
        outputs.update({"build.log": result, "check.log": check})
    outputs["environment.json"] = json.dumps(receipt, sort_keys=True).encode()
    with ZipFile(sys.stdout.buffer, "w") as stream:
        for name, raw in outputs.items():
            stream.writestr(name, raw)


if __name__ == "__main__":
    main()
