"""Join the fifth edition to historical scopes without retroactive authorization."""

from collections import Counter
from graphlib import TopologicalSorter
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from . import restatement as words, transfer as prior
from .transfer import check, verified

TRANSFER = "26e4ade38397d36ffbce55e9f7dc4f483a198f42f9dac49a316ca07dfaf073f6"
SPEC = "40637fc8e21500cc6e77c071fcfad2eb0c89e01021f2661637700a2805c17867"


def pin(value):
    return digest(encode(value))


def translate(link, changes):
    if link["path"] not in changes:
        return link
    path, uses = changes[link["path"]]
    item = uses.get(link["index"])
    if link["state"] == "withheld":
        check(item is None, "reinstated exclusion")
        return link | dict(path=path)
    check(item is not None and item["before"] == link["binding"], "unknown position")
    return link | dict(path=path, binding=item["after"])


def impact(rows, changes, roles):
    mapped, review = {}, {}
    order = TopologicalSorter({k: v["direct"] for k, v in rows.items()})
    for key in order.static_order():
        row = rows[key]
        links = row["uses"]
        active = [v for v in links if v["state"] != "withheld" and v["path"] in changes]
        parents = {k: pin(review[k]) for k in row["direct"]}
        affected = [k for k in parents if review[k]["reach"] != "outside"]
        reach = "direct" if active else "dependent" if affected else "outside"
        uses = [translate(link, changes) for link in links]
        mapped[key] = dict(uses=uses, controls=row["controls"])
        review[key] = dict(previous_scope=row["scope"], previous_uses=pin(links),
                           uses=pin(uses), parents=parents, role=roles[key], reach=reach,
                           changed=len(active), authority=None)
    return mapped, review


def compare(before, after, registry, rows, roles):
    original, current = {}, {}
    with ZipFile(BytesIO(before)) as old, ZipFile(BytesIO(after)) as new:
        def bodies(package):
            items = {}
            for name in package.namelist():
                if name.startswith("measurement/records/"):
                    check(name not in items, "duplicate record")
                    items[name] = package.read(name)
            return items
        original, current = bodies(old), bodies(new)
    spec, = [k for k in original if digest(current[k]) == SPEC]
    a, b = parse(original.pop(spec)), parse(current.pop(spec))
    check(len(original) == 115 and original == current, "other body changed")
    expected, ledger = words.rebind(a, registry, words.NAMES)
    check(pin(ledger) == words.RESOLUTION and encode(expected) == encode(b), "different bindings")
    changes = {l["previous"]: (l["current"], {v["index"]: v for v in l["occurrences"]})
               for l in ledger["links"]}
    mapped, findings = impact(rows, changes, roles)
    counts = prior.occurrences(rows, a["bindings"], pin)
    check(prior.occurrences(mapped, b["bindings"], pin) == counts, "restriction drift")
    totals = Counter((r["role"], r["reach"]) for r in findings.values())
    check(totals == {("conditional", "direct"): 294, ("conditional", "dependent"): 91,
                     ("pending", "direct"): 113, ("pending", "dependent"): 2,
                     ("historical", "direct"): 14, ("historical", "dependent"): 39,
                     ("historical", "outside"): 31}, "investigation reach")
    return dict(resolution=ledger, rows=findings, restrictions=counts)


def run(folder, combined, ledger, premises, transfer, replay, manifest):
    baseline = parse(verified(transfer, TRANSFER))
    rows = parse(verified(ledger, baseline["ledger"]))["rows"]
    history = parse(verified(premises, prior.PREMISES))["findings"]
    roles = {k: label for label, group in (("historical", history), ("conditional", baseline["reuse"]),
                                          ("pending", baseline["deferred"])) for k in group}
    check(roles.keys() == rows.keys() and len(rows) == 584, "scope population")
    product = parse(verified(folder / "candidate.json", manifest))
    archive = product["files"]["foundation.zip"]
    receipt = dict(archive=archive, library=prior.LIBRARY, harness=prior.HARNESS,
                   baseline=prior.REPLAY, ledger=baseline["ledger"], manifest=manifest, approval=None)
    verified(replay, pin(receipt))
    verified(folder / "library.zip", prior.LIBRARY)
    before = verified(combined / "foundation.zip", prior.DATA)
    after = verified(folder / "foundation.zip", archive)
    registry = {p.as_posix(): p.read_bytes() for p in Path("sces").rglob("*") if p.is_file()}
    result = compare(before, after, registry, rows, roles)
    return encode(dict(result, replay=receipt, prior=TRANSFER, authority=None))


if __name__ == "__main__":
    sys.stdout.buffer.write(run(*map(Path, sys.argv[1:-1]), sys.argv[-1]))
