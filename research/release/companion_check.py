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


def replay(raw, root):
    check(digest(raw) == KIT, "different companion")
    with ZipFile(BytesIO(raw)) as archive:
        names = archive.namelist()
        check(len(names) == len(set(names)) == 246, "unexpected files")
        index = archive.read("inventory.json")
        manifest = json.loads(index)
        check(manifest["approval"] is None and manifest["stage"] == "pre-seal", "approval drift")
        expected = manifest["files"] | {"inventory.json": digest(index)}
        check(set(names) == expected.keys(), "unexpected member")
        archive.extractall(root)
    validate(root, expected)
    with ZipFile(root / "library.zip") as library:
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
    check("loom-sampler 1.0.0 " + LOOM + " lookup unqualified, approved discovery empty" in lines
          and "conditional unverified balance 26/7 repeats" in lines, "loom result")
    check(digest(outputs[1]) == UPGRADE, "owner upgrade")
    print("Verified offline reading links, member inventory, both examples and unchanged files.")


if __name__ == "__main__":
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    with TemporaryDirectory() as temp:
        replay(Path(sys.argv[1]).read_bytes(), Path(temp).resolve())
