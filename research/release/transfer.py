"""Bind reusable scientific findings to exact operational bodies and replay receipts."""

from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

DATA = "a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87"
LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"
SCOPE = "673283939a5458d07c66ad6edbafd14baeaff5be2f18503f8efb1064155a3c49"
PREMISES = "897f10a702a75cfe9e42d2e9a6a0e0dd70f336e1816ded7efd7ce365d919e145"
DECISIONS = "e27cacbba27eeb393116650a0124448542dedd52ed24e505d5f27b328f794d50"
REPLAY = "23b4cb921a93d9668688c7ef763c1aeffd5496d527c8ae8e348c06c4461630bb"
HARNESS = "cba829c9f95d01305c6ce3e777a9f8439d2f3600b38a957f22ff0ac4268ff63f"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verified(path, expected):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, "changed " + path.name)
    return raw


def occurrences(rows, bindings, pin):
    # A branch repeats root uses. Count each occurrence once at the owning root.
    indexed = {}
    for path, claim in bindings.items():
        for use in claim["uses"]:
            key = path, use["original_index"]
            check(key not in indexed, "duplicate binding")
            indexed[key] = use
    seen, counts = set(), Counter()
    for slot, row in rows.items():
        root = "/".join(slot.split("/")[:2])
        for link in row["uses"]:
            key = link["path"], link["index"]
            if slot == root:
                check(key not in seen, "duplicate occurrence")
                seen.add(key)
                counts[link["state"]] += 1
            else:
                check(link in rows[root]["uses"] and link["control"] in row["controls"],
                      "wrong branch occurrence")
            item = indexed.get(key)
            if link["state"] == "withheld":
                check(item is None, "restored withheld evidence")
                continue
            role = "operation" if root.startswith("op/") else (
                "reference" if root.startswith("ref/") else "subject")
            check(item is not None and item[role] == root and item.get("control") == link["control"]
                  and pin(item) == link["binding"], "misbound " + slot)
            check(link["state"] == ("narrowed" if item.get("decision") == "narrow" else "retained"),
                  "lost restriction")
    check(indexed.keys() <= seen and len(seen) == 2394 and
          counts == dict(retained=2339, narrowed=20, withheld=35), "occurrence population")
    return dict(counts)


def records(raw, scope, kit, pin):
    from commons_engine import digest, parse
    with ZipFile(kit) as reader:
        for interface in scope["interfaces"].values():
            check(digest(reader.read(interface["path"])) == interface["sha256"], "changed interface")
    result = {}
    with ZipFile(BytesIO(raw)) as archive:
        profile = parse(archive.read("measurement/profile.json"))
        for slot, old in scope["records"].items():
            key = old["id"]
            entry = profile["records"][key]
            body = parse(archive.read("measurement/records/" + key + ".json"))
            check(pin(body) == old["body"] and body["selector"] == slot
                  and body["allocation"] == old["allocation"] and old["revision"] == 3
                  and entry["revision"] == 4 and entry["kind"] == old["kind"], "different " + slot)
            result[slot] = dict(body=old["body"], id=key, entry=pin(entry), previous=old["profile_entry"],
                                interfaces=old.get("interfaces", []))
            if slot == "specification":
                bindings = body["bindings"]
        check({v["id"] for v in result.values()} == profile["records"].keys() and len(result) == 116,
              "record scope")
    return result, bindings


def findings(rows, scope, history, decisions, replay, pin):
    result, controls, cases = {}, set(), set()
    totals = Counter()
    for slot, decision in decisions.items():
        row = rows[slot]
        check(row["scope"] == decision["scope"], "scope drift")
        if slot in history:
            check(decision["status"] == "historical" and history[slot]["scope"] == row["scope"],
                  "historical premise drift")
            continue
        if slot in scope["pending"]:
            check(decision["status"] == "pending", "premature transfer")
            continue
        root = "/".join(slot.split("/")[:2])
        record = scope["records"][root]
        check(decision["status"] == record["status"] == "conditional-investigation"
              and record["body"] == rows[root]["body"] and "holdout" not in row["review_triggers"],
              "unreviewed row " + slot)
        parents = {}
        for parent in row["direct"]:
            check(parent not in scope["pending"] and rows[parent]["scope"] == row["premises"][parent],
                  "deferred premise")
            parents[parent] = pin(history[parent] if parent in history else decisions[parent])
        evidence = {}
        for name, control in row["controls"].items():
            receipt = replay["controls"][name]
            check(name not in controls and receipt["scope"] == row["scope"]
                  and control["receipt"] == receipt["receipt"], "control scope")
            controls.add(name)
            evidence[name] = dict(replay=pin(receipt), local_only=not control["roles"],
                                  diagnostic=control["diagnostic"])
            totals["local"] += not control["roles"]
            totals["diagnostics"] += bool(control["diagnostic"])
        examples = {}
        for name, case in row["cases"].items():
            receipt = replay["references"][name]
            check(name not in cases and receipt["slot"] == slot and receipt["scope"] == row["scope"]
                  and receipt["case"] == case and receipt["current"] == record["definition"],
                  "reference scope")
            cases.add(name)
            examples[name] = dict(replay=pin(receipt), agreement=case["match"])
        supplemental = row["supplemental_conflict"]
        route = record.get("route", "reference")
        if root == slot:
            totals[route] += 1
            totals["supplements"] += bool(supplemental)
            if route != "reference":
                check(bool(supplemental) != bool(evidence), "missing conflict")
        else:
            totals["branches"] += 1
            check(evidence, "missing branch")
        result[slot] = dict(owner_record=root, route=route, decision=decision, parents=parents,
                            triggers=row["review_triggers"], controls=evidence, examples=examples,
                            uses=pin(row["uses"]), conflict=supplemental)
    check(len(result) == 385 and len(controls) == 449 and cases == replay["references"].keys()
          and totals == dict(domain=45, common=3, description=6, reference=7, local=41,
                             diagnostics=30, supplements=14, branches=324), "incomplete investigation")
    remaining = {k: v["scope"] for k, v in replay["controls"].items() if k not in controls}
    check(len(remaining) == 124 and set(remaining.values()) <= {rows[k]["scope"] for k in scope["pending"]},
          "unassigned controls")
    return result, dict(totals), remaining


def run(folder, inspection, ledger, premises, surface, temp, *, manifest=None):
    check(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "use -I -B -S")
    kit = temp / "library.zip"
    kit.write_bytes(verified(folder / "library.zip", LIBRARY))
    archive = DATA
    if manifest is not None:
        product = json.loads(verified(folder / "candidate.json", manifest))
        archive = product["files"]["foundation.zip"]
        check(product["files"]["library.zip"] == LIBRARY, "changed reader")
    raw = verified(folder / "foundation.zip", archive)
    verified(inspection / "research/reader_replay.py", HARNESS)
    sys.path.extend([str(kit), str(inspection)])
    from commons_engine import encode, parse
    from research import reader_replay as lab
    check(Path(lab.__file__) == inspection / "research/reader_replay.py", "different harness")
    scope = parse(verified(surface, SCOPE))
    history = parse(verified(premises, PREMISES))["findings"]
    rows = parse(verified(ledger, lab.ROWS))["rows"]
    verified(inspection / "research/finite-examples.md", lab.FINITE)
    replay = lab.replay(kit, raw, rows)
    # The historical function emits its original baseline labels. Compare in memory only.
    check(lab.pin(replay) == REPLAY, "behavior differs from baseline")
    if manifest is not None:
        # Revision-specific bindings are checked independently by revised_uses.
        verified(kit, LIBRARY)
        verified(folder / "foundation.zip", archive)
        return encode(dict(archive=archive, library=LIBRARY, harness=HARNESS, baseline=REPLAY,
                           ledger=lab.ROWS, manifest=manifest, approval=None))
    # Import decision tooling after measuring the replay's actual module population.
    from research import dispositions
    decisions = dispositions.report(ledger)
    check(lab.pin(decisions) == DECISIONS, "decision drift")
    products, bindings = records(raw, scope, kit, lab.pin)
    counts = occurrences(rows, bindings, lab.pin)
    selected, totals, deferred = findings(rows, scope, history, decisions["rows"], replay, lab.pin)
    verified(kit, LIBRARY)
    verified(folder / "foundation.zip", DATA)
    verified(folder / "library.zip", LIBRARY)
    return encode(dict(archive=DATA, library=LIBRARY, harness=HARNESS, baseline=REPLAY, ledger=lab.ROWS,
                       premises=PREMISES, scope=SCOPE, decisions=DECISIONS, records=products,
                       uses=counts, reuse=selected, totals=totals, deferred=scope["pending"],
                       deferred_controls=deferred, replay_modules=replay["modules"],
                       all_modules=lab.imports(kit), approval=None,
                       authority=None, status="conditional-investigation"))


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        args = sys.argv[1:]
        pin = args.pop() if len(args) == 6 else None
        sys.stdout.buffer.write(run(*(Path(p).resolve() for p in args), Path(tmp).resolve(), manifest=pin))
