"""Keep the historical installation reproducible and build the corrected domain adapter."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from commons_engine import digest, encode, parse

LEGACY = {
    "measurement/covariance.py": "b2ce7d9a1bf8ee63ebb56191d84badab97a7c135761c8551dbdfb6405cef0d56",
    "docs/covariance.md": "cfb66ce7c714fc548e70c00cdff351a4c6bf23489c494af0ccfff0e1049beae1",
    "docs/quantity-methods.md": "1d705f0a5b1c6f002b95a78d3508ea7a25bb46d3d89ac70b39e579a38bcb155e",
}
CURRENT = {
    "measurement/covariance.py": "33e475bab9a8ed7bad90e51d1dec39ad42ac87af96a9f80ef990fa8f0b461d49",
    "docs/covariance.md": "5a345e92eb079469446f59ab7ebeb2b69097d0b1d191cde04df209722410d407",
    "docs/quantity-methods.md": "6f68969d929cc3b27fb636b0f2af348fe36c69b2f9277723d32733883ccf1187",
}


def historical(name):
    return "research/release/legacy/" + Path(name).name + ".txt"


def restore(root):
    """Only in a newly created, detached historical inspection view."""
    for name, expected in LEGACY.items():
        old = (root / historical(name)).read_bytes()
        target = root / name
        if digest(old) != expected or digest(target.read_bytes()) != CURRENT[name]:
            raise ValueError("changed correction input " + name)
        if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()):
            raise ValueError("indirect historical target")
        target.write_bytes(old)


def build(library, replacements):
    from .distribution import archive
    from .isolated_recorded import LIBRARY

    if digest(library) != LIBRARY or {k: digest(v) for k, v in replacements.items()} != CURRENT:
        raise ValueError("wrong domain reader inputs")
    with ZipFile(BytesIO(library)) as source:
        files = {name: source.read(name) for name in source.namelist()}
    manifest = parse(files.pop("library.json"))
    for name, pin in LEGACY.items():
        if digest(files[name]) != pin:
            raise ValueError("wrong predecessor " + name)
    files.update(replacements)
    files["domain.json"] = encode(dict(profile="measurement/domain-reader/1",
                                       predecessor=LIBRARY, engine=manifest["engine"],
                                       files={k: digest(v) for k, v in files.items()},
                                       approval=None))
    return archive(files)


def attach(files, reading, source):
    from .companion import inventory, blobs

    corrected = blobs(inventory(source), CURRENT)
    files["domain.zip"] = build(files["library.zip"], corrected)
    reading.update({k: v for k, v in corrected.items() if k.endswith(".md")})
