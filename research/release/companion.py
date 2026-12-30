"""Build an offline reading copy alongside unchanged, independently pinned inputs."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from zipfile import ZipFile, ZipInfo

from commons_engine import encode, parse
from .isolated_recorded import HOST, LIBRARY, require, verified
from .owner_upgrade import ARCHIVE, AUTHOR, DOC

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "fafdb80014878b4d54436ff08b218b4a2f2ca243"
ROUTE = "81e9868e804c892cc8d83c734aab775bf8491782bd90eaf0f033d4a13c4d4e94"
URL = "https://github.com/software-commons/measurement-index/blob/"
LINK = re.compile(r"\]\(([^)]+)\)")
SUPPLEMENT = {
    "docs/downstream-publisher.md", "docs/recorded-use.md", "docs/governance.md", "docs/probe.md",
    "research/release/external_consumer.md", "research/release/owner-upgrade.md",
    "research/release/owner_upgrade.py", "research/owner_rehearsal.py",
    "research/release/external_consumer.py", "measurement/recorded.py",
}


def digest(raw):
    return sha256(raw).hexdigest()


def git(*args, data=None):
    return subprocess.check_output(["git", "--no-replace-objects", *args], input=data, cwd=ROOT)


def inventory(source=SOURCE):
    paths = {}
    for line in git("ls-tree", "-rz", source).split(b"\0")[:-1]:
        header, path = line.decode().split("\t", 1)
        mode, kind, key = header.split()
        if mode in {"100644", "100755"} and kind == "blob":
            paths[path] = key
    return paths


def blobs(paths, names):
    names = sorted(names)
    stream = BytesIO(git("cat-file", "--batch", data="".join(paths[p] + "\n" for p in names).encode()))
    result = {}
    for name in names:
        key, kind, size = stream.readline().decode().split()
        require(key == paths[name] and kind == "blob", "wrong object")
        result[name] = stream.read(int(size))
        require(len(result[name]) == int(size) and stream.read(1) == b"\n", "truncated blob")
    require(not stream.read(), "unexpected object")
    return result


def links(name, raw, handle):
    if not name.endswith(".md"):
        return raw

    def change(match):
        ref = match[1]
        if ref.startswith(("https://", "http://", "#")):
            return match[0]
        file, mark, section = ref.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(name), file))
        require(re.fullmatch(r"[a-zA-Z0-9_.\-/]+", path) and not path.startswith(("/", "../")),
                "bad link " + ref)
        return handle(path, mark + section) or match[0]

    return LINK.sub(change, raw.decode()).encode()


def targets(files):
    result = set()
    for name, raw in files.items():
        links(name, raw, lambda path, _: result.add(path))
    return result


def reading_copy(library, source=SOURCE):
    with ZipFile(BytesIO(library)) as archive:
        bundled = {k: archive.read(k) for k in archive.namelist()}
    missing = targets(bundled) - bundled.keys()
    require(len(missing) == 102, "changed guide scope")
    paths = inventory(source)
    guides = {n: v for n, v in bundled.items() if n.endswith(".md")}
    guides.update(blobs(paths, SUPPLEMENT))
    needed = targets(guides) - guides.keys()
    require(missing <= needed | guides.keys(), "incomplete local references")
    local = {n: bundled[n] for n in needed if n in bundled}
    extra = blobs(paths, needed - bundled.keys())
    members = guides.keys() | local.keys() | extra.keys()
    redirects = {}
    for name, original in extra.items():
        def reference(path, fragment):
            if path not in members:
                require(path in paths and name.startswith("research/"), "missing " + name + " -> " + path)
                redirects.setdefault(name, {})[path] = paths[path]
                return "](" + URL + source + "/" + path + fragment + ")"
        local[name] = links(name, original, reference)
    files = guides | local
    require(targets(files) <= files.keys(), "unresolved reading copy")
    require(digest(files["measurement/recorded.py"]) == HOST
            and digest(files["research/owner_rehearsal.py"]) == AUTHOR, "installation drift")
    return files, dict(local_additions=sorted(missing), ancillary_sources=redirects,
                       original_sha256={n: digest(extra[n]) for n in redirects})


def build(folder, report):
    library = verified(folder / "library.zip", LIBRARY)
    foundation = verified(folder / "foundation.zip", ARCHIVE)
    raw = (folder / "routing.json").read_bytes()
    routes = parse(raw)
    require(encode(routes) == raw and re.fullmatch("[0-9a-f]{64}", report)
            and routes["common"].pop("report_sha256") == report, "different evaluation")
    route = encode(routes)
    require(digest(route) == ROUTE and routes["knowledge"] == DOC and routes["approval"] is None,
            "routing mismatch")
    reading, provenance = reading_copy(library)
    files = {"library.zip": library, "foundation.zip": foundation, "routes.json": route,
             "README.md": Path(__file__).with_name("companion-guide.md.in").read_bytes()}
    return pack(files, reading, dict(source=SOURCE, document=DOC, approval=None,
                                     stage="pre-seal", guides=provenance))


def pack(files, reading, info):
    files = files | {"reading/" + n: v for n, v in reading.items()}
    library = files["library.zip"]
    with ZipFile(BytesIO(library)) as archive:
        for item in ("LICENSE", "NOTICE"):
            path = "commons_engine/" + item
            files[path] = archive.read(path)
    files["inventory.json"] = encode(dict(info, files={n: digest(v) for n, v in files.items()}))
    require(targets({"README.md": files["README.md"]}) <= files.keys(), "broken entry point")
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name, raw in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, raw)
    return output.getvalue()


if __name__ == "__main__":
    folder, report, target = sys.argv[1:]
    data = build(Path(folder), report)
    with Path(target).open("xb") as stream:
        stream.write(data)
    print(digest(data))
