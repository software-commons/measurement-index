"""Inventory an already admitted read-only Linux snapshot from outside its tree."""

from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

SELECTION = {"sces/publication.json", "sces/releases/measurement-index-v1/claims.json",
             "sces/releases/measurement-index-v1/qualification.json"}
PRODUCTS = {"cases.json", "foundation.zip", "library.zip", "routing.json"}


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def canonical(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def readonly(path):
    require(sys.platform == "linux" and os.statvfs(path).f_flag & os.ST_RDONLY,
            "need a read-only Linux mount: " + str(path))


def scan(root):
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            "expected physical snapshot root")
    rows, blobs = {}, {}
    device = root.stat().st_dev

    def visit(path):
        key = path.relative_to(root).as_posix()
        key.encode("utf-8")
        info = path.lstat()
        directory = stat.S_ISDIR(info.st_mode)
        require(info.st_dev == device and (directory or stat.S_ISREG(info.st_mode)),
                "unexpected filesystem entry: " + key)
        readonly(path)
        row = rows[key] = dict(mode=oct(stat.S_IMODE(info.st_mode)))
        if directory:
            row["kind"] = "directory"
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            require(info.st_nlink == 1, "shared file: " + key)
            value = sha256()
            # Recreate Git's existing blob identifiers for the tracked map only.
            tracked = key.startswith("checkout/") and not key.startswith("checkout/.git/")
            if tracked:
                require(not info.st_mode & 0o111, "unexpected executable: " + key)
                blob = sha1(f"blob {info.st_size}\0".encode(), usedforsecurity=False)
            with path.open("rb") as stream:
                require(os.path.samestat(info, os.fstat(stream.fileno())), "changed file")
                while data := stream.read(1048576):
                    value.update(data)
                    if tracked:
                        blob.update(data)
                require(stream.tell() == info.st_size, "changed size")
            row.update(kind="file", size=info.st_size, sha256=value.hexdigest())
            if tracked:
                blobs[key.removeprefix("checkout/")] = blob.hexdigest()
        after = path.lstat()
        require(os.path.samestat(after, info) and after.st_mode == info.st_mode
                and after.st_size == info.st_size and after.st_ctime_ns == info.st_ctime_ns
                and after.st_mtime_ns == info.st_mtime_ns, "changed entry: " + key)

    visit(root)
    return rows, sha256(canonical(blobs)).hexdigest()


def inventory(root, manifest, distribution, kit):
    rows, tracked = scan(root)

    def check_file(path, digest):
        require(re.fullmatch("[a-f0-9]{64}", digest) and rows.get(path, {}).get("sha256") == digest,
                "different or missing " + path)

    check_file("artifacts/candidate.json", manifest)
    check_file("artifacts/distribution.zip", distribution)
    check_file("artifacts/consumer.zip", kit)
    raw = (root / "artifacts/candidate.json").read_bytes()
    event = json.loads(raw)
    require(canonical(event) == raw and sha256(raw).hexdigest() == manifest, "event manifest")
    source, candidate = event["source"], event["candidate"]
    require(source != candidate and all(re.fullmatch("[a-f0-9]{40}", v) for v in (source, candidate))
            and event["tracked_blobs"] == tracked, "different candidate tree")
    check_file("checkout/.git/HEAD", sha256((candidate + "\n").encode()).hexdigest())
    require(event["selection"].keys() == SELECTION and event["files"].keys() == PRODUCTS,
            "incomplete product")
    for path, digest in event["selection"].items():
        check_file("checkout/" + path, digest)
    for path, digest in event["files"].items():
        check_file("artifacts/" + path, digest)
    return canonical(dict(source=source, candidate=candidate, tracked_blobs=tracked, manifest=manifest,
                          distribution=distribution, consumer=kit, entries=rows, approval=None))


def compare(raw, pin):
    require(sha256(raw).hexdigest() == pin, "snapshot inventory differs")
    return pin


if __name__ == "__main__":
    action, path, manifest, distribution, kit, *expected = sys.argv[1:]
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    result = inventory(Path(path), manifest, distribution, kit)
    if action == "record" and not expected:
        sys.stdout.buffer.write(result)
    elif action == "check" and len(expected) == 1:
        print(compare(result, expected[0]))
    else:
        raise ValueError("expected record or check with one external inventory digest")
