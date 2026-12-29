"""Compile the MI-1 consumer surface from reviewed inputs without granting authority."""
import ast
from collections import Counter
from graphlib import TopologicalSorter
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from research import dispositions, extended_replay
from research.ledger import BRANCHES, ROOT, rows
from research.reader_replay import ARCHIVE, ROWS, check, verified

DECISIONS = "e27cacbba27eeb393116650a0124448542dedd52ed24e505d5f27b328f794d50"
FOLDER = ROOT / "release"


def interfaces(files, paths):
    """Index declared public source locations. Never run an entry named by a product."""
    result, mapping, trees = {}, {}, {}
    for row in paths:
        targets = row["interfaces"].split()
        check(targets and len(targets) == len(set(targets)), "missing or duplicate interface")
        for symbol in targets:
            package, module, *names = symbol.split(".")
            path = package + "/" + module + ".py"
            check(package in ("commons_engine", "measurement") and path in files
                  and len(names) in (1, 2) and all(n.isidentifier() and not n.startswith("_")
                                                    for n in names), "unknown public interface")
            if path not in trees:
                trees[path] = ast.parse(files[path])
            node = trees[path]
            for i, name in enumerate(names):
                kind = ast.FunctionDef if i == len(names) - 1 else ast.ClassDef
                found = [n for n in node.body if isinstance(n, kind) and n.name == name]
                check(len(found) == 1, "unresolved interface " + symbol)
                node = found[0]
            result[symbol] = dict(path=path, sha256=digest(files[path]))
        for member in row["members"].split():
            key = member if member.startswith("ref/") else "op/" + member
            check(key not in mapping, "duplicate assignment")
            mapping[key] = dict(role=row["role"], interfaces=targets)
    return result, mapping


def binding(doc, profile, files):
    records = {r["id"]: r for r in doc["records"]}
    check(len(records) == len(doc["records"]) == 116 and records.keys() == profile["records"].keys(),
          "record population")
    result, allocations = {}, set()
    for key, entry in profile["records"].items():
        raw = files["measurement/records/" + key + ".json"]
        body = parse(raw)
        slot, allocation = body["selector"], body["allocation"]
        common = records[key]
        facts = {k: v["value"] for k, v in common["facts"].items()}
        aliases = [] if slot == "specification" else [slot]
        check(slot not in result and allocation not in allocations and common["aliases"] == aliases
              and body["state"] == "pre-seal" and body["kind"] == entry["kind"]
              and facts == dict(namespace=entry["namespace"], kind=entry["kind"],
                                body_sha256=digest(raw), revision=entry["revision"]),
              "different record identity")
        check(set(entry["operations"]) == {"inspect"} and not entry["operations"]["inspect"]["computation"],
              "unexpected capability")
        allocations.add(allocation)
        result[slot] = (dict(id=key, allocation=allocation, revision=entry["revision"], kind=body["kind"],
                             body=digest(raw), profile_entry=digest(encode(entry))), body)
    return result


def operation(row, body, route, rules, decision):
    task = body["task"]
    family, name = task["question"].split(" / ")
    check(row["family"] == family and row["route"] == task["route"]
          and name in row["members"].split() and body["selector"] == "op/" + name,
          "different operation route")
    check((task["route"] == "common") == (name in rules)
          and (route["role"] == "common-rule") == (name in rules), "common rule mismatch")
    if task["route"] == "description":
        check(route == dict(role="description", interfaces=["measurement.specialist.binding",
                                                             "measurement.specialist.inspect"]),
              "external execution")
    branches = body["branches"]
    check(set(branches) == set(BRANCHES) | {"conflict"}, "branch inventory")
    for branch in BRANCHES:
        branch_decision = decision[body["selector"] + "/" + branch]
        check(branch_decision["status"] == decision[body["selector"]]["status"], "branch status")
    return dict(family=family, route=task["route"], objective=task["scope"], adverse=task["challenge"],
                common_rule=rules.get(name), branches=branches, conflict_review=body["supplemental_conflict"],
                computation="external-only" if task["route"] == "description" else "no-grant")


def holdout(base, decision):
    """Recompute the complete blocked set from prerequisite edges, including negative membership."""
    check(base.keys() == decision.keys() and "21" in base, "different obligation universe")
    graph = {k: row["direct"] for k, row in base.items()}
    for key, parents in graph.items():
        check(len(parents) == len(set(parents)) and set(parents) <= graph.keys(),
              "invalid prerequisites " + key)
    blocked = {}
    for key in TopologicalSorter(graph).static_order():
        unresolved = sorted(p for p in graph[key] if p in blocked)
        if key == "21" or unresolved:
            blocked[key] = unresolved
        check((key in blocked) == ("holdout" in base[key]["review_triggers"])
              == (decision[key]["status"] == "pending"), "holdout boundary " + key)
    return blocked


def compile_scope(archive, reader, ledger):
    data = verified(archive, ARCHIVE)
    kit = verified(reader, extended_replay.READER)
    with ZipFile(BytesIO(data)) as z:
        files = {p: z.read(p) for p in z.namelist()}
    with ZipFile(BytesIO(kit)) as z:
        sources = {p: z.read(p) for p in z.namelist()}
    manifest = parse(sources.pop("kit.json"))
    check(manifest["files"] == {k: digest(v) for k, v in sources.items()}
          and manifest["candidate"] == ARCHIVE and manifest["stage"] == "inspection-only", "reader mismatch")
    public, mapping = interfaces(sources, rows(FOLDER, "paths.psv", "role members interfaces"))
    report = dispositions.report(ledger)
    check(digest(encode(report)) == DECISIONS, "review drift")
    decision = report["rows"]
    base = parse(verified(ledger, ROWS))["rows"]
    doc = parse(files["knowledge.json"])
    profile = parse(files["measurement/profile.json"])
    entries = binding(doc, profile, files)
    rules = {spec["kind"]: key for key, spec in doc["rules"]["operations"].items()}
    check(len(rules) == len(doc["rules"]["operations"]) == 7 and sorted(rules) == sorted(doc["requires"]),
          "different common surface")
    families = {}
    for row in rows(ROOT, "operations.psv", "family route members requires positive adverse"):
        for member in row["members"].split():
            key = "op/" + member
            check(key not in families, "duplicate operation")
            families[key] = row
    records = {}
    for key, (item, body) in entries.items():
        if key != "specification":
            check(base[key]["body"] == item["body"] and decision[key]["scope"] == base[key]["scope"],
                  "different evidence binding " + key)
            item.update(status=decision[key]["status"], review_scope=decision[key]["scope"],
                        prerequisites=base[key]["direct"])
        if item["kind"] in {"operation", "reference"}:
            route = mapping.pop(key)
            item.update(route)
            if item["kind"] == "operation":
                item.update(operation(families.pop(key), body, route, rules, decision))
            else:
                raw = body["definition"].encode()
                definition = parse(raw)
                check(digest(raw) == body["sha256"] and key == "ref/" + definition["id"],
                      "different reference definition")
                item.update(definition=body["sha256"], definition_revision=definition["revision"],
                            computation="no-grant")
        records[key] = item
    pending = holdout(base, decision)
    check(len(pending) == 115, "different holdout count")
    counts = Counter(v["route"] for v in records.values() if "route" in v)
    check(not mapping and not families and counts == dict(description=6, common=7, composition=6, domain=51),
          "incomplete surface")
    return dict(contract="measurement/inspection-scope/1", dataset=doc["dataset"],
                edition=doc["edition"], source=doc["source"], owner=profile["owner"],
                archive=ARCHIVE, reader=extended_replay.READER, engine=manifest["engine"],
                document=digest(files["knowledge.json"]), decisions=DECISIONS, ledger=ROWS,
                interfaces=public, records=records, pending=pending, projection=profile["projection"],
                common_exclusions=doc["coverage"]["exclusions"], limits=profile["limits"],
                stage="inspection-only", grants=[], approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(compile_scope(*map(Path, sys.argv[1:]))))
