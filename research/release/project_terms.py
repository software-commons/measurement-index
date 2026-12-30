"""Bind reviewed project files separately from upstream credits. Never grant rights."""

from commons_engine import digest
from .registry_epochs import require

# Project license only. The Engine's separate files retain their own bindings.
PINS = {"LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"}
NAMES = frozenset({"LICENSE", "NOTICE"})


def verify(files, *, required=False):
    require(PINS.keys() <= NAMES and (not (required or PINS) or "LICENSE" in PINS),
            "missing project license or unexpected terms path")
    require(files.keys() & NAMES == PINS.keys(), "project terms inventory mismatch")
    for path, pin in PINS.items():
        require(files[path].strip() and digest(files[path]) == pin, "different project " + path)
    return {path: files[path] for path in PINS}


def from_source(paths, *, required=False):
    from .companion import blobs
    names = paths.keys() & NAMES
    return verify(blobs(paths, names) if names else {}, required=required)


def copy_for_inspection(root, output):
    from shutil import copyfile
    for name in sorted(NAMES):
        item = root / name
        if item.exists() or item.is_symlink():
            require(item.is_file() and not item.is_symlink(), "invalid project terms file")
            copyfile(item, output / name)


if __name__ == "__main__":
    import sys
    from .companion import inventory
    source, = sys.argv[1:]
    from_source(inventory(source), required=True)
