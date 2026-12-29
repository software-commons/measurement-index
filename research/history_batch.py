"""Local shadow only. Read small historical blobs as a single binary stream."""

from io import BytesIO
import re
import subprocess

PREFIXES = ("sces/records", "sces/artifacts", "sces/releases", "sces/advisories")
LIMIT = 16 * 1024 * 1024


class Fallback(Exception):
    """Use the original history reader for the whole check."""


def inventory(raw):
    if raw and not raw.endswith(b"\0"):
        raise Fallback("truncated tree")
    total = 0
    for line in raw.split(b"\0")[:-1]:
        match = re.fullmatch(rb"100644 blob ([0-9a-f]{40}) +([0-9]+)\t([a-zA-Z0-9_./-]+)", line)
        if not match:
            raise Fallback("unexpected tree entry")
        oid, length, path = match.groups()
        total += int(length)
        if total > LIMIT:
            raise Fallback("byte limit")
        yield oid, int(length), path.decode("ascii")


def unpack(entries, raw):
    stream = BytesIO(raw)
    for oid, size, path in entries:
        header = oid + b" blob " + str(size).encode() + b"\n"
        if stream.read(len(header)) != header:
            raise Fallback("object mismatch")
        blob = stream.read(size)
        if len(blob) != size or stream.read(1) != b"\n":
            raise Fallback("truncated blob")
        yield path, blob
    if stream.read(1):
        raise Fallback("extra data")


def read(root, base):
    def run(*args, data=b""):
        result = subprocess.run(["git", "-C", str(root), *args], input=data, capture_output=True)
        if result.returncode:
            raise Fallback("git read failed")
        return result.stdout

    tree = run("ls-tree", "-rlz", base, "--", *PREFIXES)
    entries = list(inventory(tree))
    if not entries:
        return []
    request = b"".join(oid + b"\n" for oid, _, _ in entries)
    return list(unpack(entries, run("cat-file", "--batch", data=request)))


def history(registry, policy, base, trace, original):
    if not isinstance(base, str) or not re.fullmatch("[0-9a-f]{40}", base):
        return original(base)
    try:
        rows = read(registry.root, base)
    except (Fallback, OSError) as exc:
        trace["fallback"] = str(exc)
        return original(base)
    trace["batch"] = len(rows)
    releases = set()
    for path, data in rows:
        policy.require(registry.file(path) == data, "history-rewrite", path)
        if path.startswith("sces/releases/"):
            releases.add(path.split("/")[2])
    selection = "sces/publication.json"
    old = policy.git(registry.root, "ls-tree", "--name-only", base, "--", selection)
    previous = None
    if old:
        previous = policy.decode(policy.git(registry.root, "show", f"{base}:{selection}"),
                                 "previous selection")
    return previous, releases
