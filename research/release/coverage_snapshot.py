"""Reconcile MI-1 discovery and investigation depth at immutable inspection inputs."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from commons_engine import digest, encode, parse
from research import coverage, dispositions, identities, reference_inventory
from research.check_eligibility import EDITION_LIMIT
from research.distribution_inventory import PREMISES
from research.ledger import ROOT
from research.packet import encode as pretty
from research.reader_replay import ROWS, check, verified
from research.release.scope import DECISIONS

BASE = ROOT.parent
FOLDER = BASE / "registry/coverage"
SCOPE = "673283939a5458d07c66ad6edbafd14baeaff5be2f18503f8efb1064155a3c49"
SCHEMA = BASE / "schemas/domain/coverage.schema.json"


def manifest(directory):
    paths = sorted(directory.rglob("*"))
    check(directory.is_dir() and not directory.is_symlink()
          and not any(p.is_symlink() for p in paths), "indirect coverage input")
    return {path.relative_to(BASE).as_posix(): digest(path.read_bytes()) for path in paths if path.is_file()}


def reconcile(records, entries):
    used = set()
    claims = set()
    kinds = Counter()
    reasons = Counter()
    for slot, entry in entries.items():
        key, allocation = entry["id"], entry["allocation"]
        check(key != allocation and key not in used and allocation not in used
              and key in records and allocation in records, "unpaired identity")
        entity, lead = records[key], records[allocation]
        check(entity["record"] == "entities" and lead["record"] == "candidates"
              and entity["lead"] == allocation and lead["entity"] == key
              and entity["origin"] == lead["origin"] and lead["origin"]["selector"] == slot
              and entity["kind"] == entry["kind"] and lead["reason"].strip()
              and lead["disposition"] == "allocated", "different allocation")
        origin = lead["origin"]
        path = BASE / origin["path"]
        check(origin["commit"] == identities.ORIGIN and path.resolve().is_relative_to(BASE)
              and digest(path.read_bytes()) == origin["sha256"], "changed lead origin")
        used.update((key, allocation))
        claims.update(entity["claims"])
        kinds[entry["kind"]] += 1
        reasons[lead["disposition"]] += 1
    check(used == records.keys(), "unaccounted identity")
    return dict(leads=dict(reasons), entities=dict(kinds), allocation_claim_revisions=len(claims)), claims


def depth(ledger, assessments, findings, pending):
    check(ledger.keys() == assessments.keys() and len(ledger) == 584, "obligation universe")
    groups = defaultdict(lambda: defaultdict(list))
    for key, record in assessments.items():
        family, _, member = key.partition("/")
        if not member:
            family = "linked" if key.isalpha() else "foundation"
        elif family == "op" and "/" in member:
            family = "branch"
        state = record["status"]
        check((state == "historical") == (key in findings) and (state == "pending") == (key in pending)
              and state in {"historical", "pending", "conditional-investigation"}, "wrong depth " + key)
        groups[family][state].append(key)
    return {k: {s: sorted(items) for s, items in values.items()} for k, values in groups.items()}


def evidence(ledger, claims, premises):
    links = {}
    for row in ledger.values():
        for item in row.get("claim_links", []):
            key = f"sces/records/claim/{item['id']}--{item['revision']}.json"
            value = item["evidence"], item["verification"], item["sha256"]
            check(links.setdefault(key, value) == value, "conflicting claim disposition")
    review = premises["claims"]
    supported = {k for k, v in links.items() if v[:2] == ("supported", "independently-reviewed")}
    check(review.keys() <= claims <= links.keys() and review.keys() <= supported,
          "unsupported claim population")
    records = manifest(BASE / "sces/records")
    check({k: v[2] for k, v in links.items()} ==
          {k: v for k, v in records.items() if k.startswith("sces/records/claim/")},
          "unmapped claim revision")
    artifacts = manifest(BASE / "sces/artifacts")
    pinned = {**records, **artifacts, "sces/adoption.json": digest((BASE / "sces/adoption.json").read_bytes())}
    check(all(pinned.get(k) == h for k, h in premises["evidence"].items()), "premise byte drift")
    history = Counter(parse((BASE / k).read_bytes())["evidence"] for k in records
                      if k.startswith("sces/records/disposition/"))
    sources = [parse((BASE / k).read_bytes()) for k in records if k.startswith("sces/records/source/")]
    return dict(claim_identities=len({p.rsplit("--", 1)[0] for p in links}),
                latest_by_revision=dict(Counter(v[0] for v in links.values())),
                disposition_history=dict(history), inspection_claims=len(review),
                outside_inspection=sorted(supported - review.keys()),
                source_identities=len({r["id"] for r in sources}), source_revisions=len(sources),
                inspection_sources=len(premises["sources"]),
                inspection_source_identities=len({r["id"] for r in premises["sources"].values()}),
                inspection_artifacts=len(premises["artifacts"]),
                evidence_files=len(premises["evidence"]), registry=digest(encode(pinned)))


def build(scope_file, rows_file, premises_file):
    scope = parse(verified(scope_file, SCOPE))
    premises = parse(verified(premises_file, PREMISES))
    report = dispositions.report(rows_file)
    check(digest(encode(report)) == DECISIONS and premises["cutoff"] == EDITION_LIMIT
          and scope["ledger"] == premises["original"] == ROWS, "different investigation")
    population, claims = reconcile(identities.inventory(), scope["records"])
    drafts = reference_inventory.inventory()
    check(all(scope["records"]["ref/" + k]["definition_revision"] == v["revision"] + 1
              for k, v in drafts.items()), "reference revision")
    population.update(definition_drafts=len(drafts), released=0)
    ledger = coverage.coverage()
    logs = manifest(ROOT / "discovery")
    searches = {}
    for key, row in ledger.items():
        if key.startswith("search/"):
            query, = row["query_mentions"]
            path = "research/" + query["path"]
            check(logs[path] == query["sha256"], "different discovery log")
            searches[key] = dict(authority=row["owner"], path=path, line=query["line"])
    check(len(searches) == 36, "query inventory")
    inputs = {p: digest((ROOT / p).read_bytes()) for p in
              ("charter.md", "independent-scope.md", "reconciliation.md", "search.psv",
               "claim-links.psv", "references.psv", "operations.psv")}
    for group in ("candidates", "entities"):
        inputs[group] = digest(encode(manifest(BASE / "registry" / group)))
    inputs.update(scope=SCOPE, premises=PREMISES, ledger=ROWS, assessments=DECISIONS,
                  schema=digest(SCHEMA.read_bytes()))
    dimensions = depth(ledger, report["rows"], premises["findings"], scope["pending"])
    check(Counter(s for group in dimensions.values() for s, keys in group.items() for _ in keys)
          == report["counts"], "depth totals")
    return dict(contract="measurement/coverage/1", edition="MI-1", cutoff=EDITION_LIMIT,
                predecessor=None, selection=None, stage="inspection-only", inputs=inputs,
                method="research/charter.md", reconciliation="research/reconciliation.md",
                included="Measurement foundations, specification and seven reference methods",
                excluded=["Domain censuses", "Participant and campaign data", "Decision preferences",
                          "Post-cutoff source editions", "Synthetic records as scientific evidence"],
                access_limits=["English discovery frame", "Restricted full texts and unavailable translations",
                               "Inaccessible search results remain leads. See the individual discovery logs."],
                population=population, searches=searches, logs=logs,
                evidence=evidence(ledger, claims, premises), counts=report["counts"],
                dimensions=dimensions,
                outside_release=["All inspection findings pending separate qualification and authorization"],
                inapplicable=[])


def verify(snapshot, folder=FOLDER):
    from jsonschema import Draft202012Validator
    schema = parse(SCHEMA.read_bytes())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    current = folder / "current.json"
    raw = pretty(snapshot)
    name = "snapshots/" + digest(raw) + ".json"
    pointer = dict(contract="measurement/coverage-pointer/1", path=name, sha256=digest(raw))
    for path, value in ((current, pointer), (folder / name, snapshot)):
        validator.validate(value)
        check(not folder.is_symlink() and not path.parent.is_symlink() and not path.is_symlink()
              and path.read_bytes() == pretty(value), "coverage mismatch " + path.name)
    return pointer


if __name__ == "__main__":
    record = build(*map(Path, sys.argv[1:]))
    sys.stdout.buffer.write(encode(verify(record)))
