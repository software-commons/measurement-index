"""Bind the scoped theory and assignments to the current local evidence inventory."""

from csv import DictReader
from pathlib import Path
import sys

from commons_engine import digest, encode, parse
from . import decision_basis as basis, impact
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess, require_editions
from .ledger import ROOT
from .obligation_review import check, pin, read_bodies
from .reader_replay import ROWS, verified

REVIEW = "dddc848ceb90a66fff01592d284c4d8c0566374dab9f12a1ad10462c73a13154"


def path_for(ref):
    return f"sces/records/{ref['kind']}/{ref['id']}--{ref['revision']}.json"


def validate_files(spec, eligibility):
    keys, editions = eligibility
    adoption = "sces/adoption.json"
    checks = {adoption: digest((ROOT.parent / adoption).read_bytes())}
    origins = {}
    for path, text in spec["evidence"].items():
        raw = (ROOT.parent / path).read_bytes()
        check(raw == text.encode() and path == path_for(parse(raw)), "changed evidence " + path)
        checks[path] = digest(raw)
        if path.startswith("sces/records/source/"):
            origins[path] = parse(raw)
    for path, expected in spec["verification"].items():
        verified(ROOT.parent / path, expected)
        checks[path] = expected
    for path, entry in spec["artifacts"].items():
        raw = verified(ROOT.parent / path, entry["sha256"])
        check(len(raw) == entry["size"] and entry["owners"]
              and all(owner in checks for owner in entry["owners"]), "artifact owner or size")
        checks[path] = entry["sha256"]
    selected = {}
    for path in spec["bindings"]:
        claim = parse(spec["evidence"][path].encode())
        key = ("claim", claim["id"], claim["revision"])
        check(key in keys and key not in selected, "unsupported or duplicate revision")
        selected[key] = path
    require_editions(editions, selected)
    sources = {selected[row["claim"]]: row["sources"] for row in editions if row["claim"] in selected}
    claims = {}
    for path, binding in spec["bindings"].items():
        claim = parse(spec["evidence"][path].encode())
        state = parse(spec["evidence"][binding["disposition"]].encode())
        runs = {phase: path_for(state[phase]) for phase in ("research", "review")}
        check(all(p in spec["verification"] for p in runs.values())
              and path_for(state["target"]) == path, "different review references")
        claims[path] = dict(digest=checks[path], reviews=runs, sources=sources[path],
                            dependencies=binding["dependencies"], disposition=binding["disposition"],
                            limitations=claim["limitations"], conditions=claim["conditions"],
                            revalidation=claim["revalidation"])
    check(len(checks) == 1264 and len(origins) == 41 and len(claims) == 218, "inventory coverage")
    return checks, claims, origins


def occurrences(spec, rows):
    retained = {}
    for path, entry in spec["bindings"].items():
        for use in entry["uses"]:
            if "subject" not in use or use["subject"] == "21":
                continue
            name = use["subject"]
            key = path, use["original_index"]
            check(key not in retained and use["basis"] == rows[name]["scoped_basis"]
                  and use["basis"] and use["use"], "changed subject use")
            retained[key] = use
    return retained


def local_uses(name, row, retained):
    links = {}
    for item in row["uses"]:
        path = item["path"]
        key = path, item["index"]
        if item["state"] == "withheld":
            check(key not in retained and path in row["excluded_leads"], "restored exclusion")
            continue
        use = retained.pop(key, None)
        check(item["state"] == "retained" and use and use["subject"] == name
              and pin(use) == item["binding"] and path not in links, "unmatched occurrence")
        links[path] = use
    check(links.keys() == row["retained_leads"].keys(), "lead occurrence coverage")
    return links


def reviewed_files(name):
    names, _ = basis.DECISIONS[name]
    paths = [path for path in names if path.startswith(("tests/", "measurement/", "research/decisions/"))
             or path == "research/origins.py"]
    check(any(p.startswith("tests/") for p in paths)
          and f"research/decisions/{name}-review.md" in paths, "missing review or tests")
    return {p: digest((ROOT.parent / p).read_bytes()) for p in paths}


def assignments():
    result = {}
    for table in ("challenges", "searches"):
        with (ROOT / "decisions" / (table + ".psv")).open(encoding="utf8") as stream:
            for item in DictReader(stream, delimiter="|"):
                check(item["row"] not in result, "duplicate assignment")
                result[item["row"]] = item
    return result


def reconcile(data, bodies, previous, claims):
    rows = data["rows"]
    scope = {name: row for name, row in rows.items() if row["previous"] == "closed-within-scope"}
    changed = data["amendments"]["findings"]
    retained = occurrences(bodies["specification"], rows)
    tables = assignments()
    result = {}
    for name, row in sorted(scope.items(), key=lambda item: ("/" in item[0], item[0])):
        check(pin(dict(slot=name, inputs={k: v for k, v in row.items() if k != "scope"}))
              == row["scope"], "different scoped investigation")
        check(row["decision"] is None and "holdout" not in row["review_triggers"]
              and bool(row["review_triggers"]) == (name in changed), "unreviewed scope change")
        check(previous[name]["basis"] == row["previous_basis"]
              and row["premises"] == {p: rows[p]["scope"] for p in row["direct"]}, "premise drift")
        parents = {p: pin(result[p]) for p in row["direct"]}
        check(not ((set(row["superseded"]) | set(row["excluded_leads"])) & claims.keys()),
              "retired or excluded evidence in projection")
        for path, link in row["retained_leads"].items():
            check(link["digest"] == claims[path]["digest"] and link["subjects"]
                  and all((p == name or p in parents) and path in rows[p]["retained_leads"]
                          for p in link["subjects"]), "unbound scientific lead")
        record = dict(scope=row["scope"], previous=row["previous_basis"], parents=parents,
                      amendment=changed.get(name), retained=row["retained_leads"],
                      excluded=row["excluded_leads"], superseded=row["superseded"])
        if name in changed:
            check(changed[name]["scope"] == row["scope"] and changed[name]["premises"] == row["premises"],
                  "wrong amendment")
        if name in bodies:
            body = bodies[name]
            revised = name in ("08", "I")
            check(pin(body) == row["body"] and body["basis"] == row["scoped_basis"]
                  and body["previous_basis"] == (row["previous_basis"] if revised else None)
                  and (body["basis"] != row["previous_basis"]) == revised, "different subject")
            record.update(task=body["task"], finding=digest(body["finding"].encode()),
                          effective=body["basis"], files=reviewed_files(name),
                          uses=local_uses(name, row, retained), role="bounded-finding")
        else:
            assignment = tables[name]
            check(parents and assignment["subjects"].split() == row["direct"]
                  and not row["uses"] and row["body"] is None, "assignment parent mismatch")
            record.update(historical_assignment=assignment, role="assignment-only")
        result[name] = record
    check(not retained and len(result) == 84 and len(changed) == 22, "incomplete review transfer")
    return result


def report(policy, archive, ledger):
    verified(ROOT / "premise-review.md", REVIEW)
    data = parse(verified(ledger, ROWS))
    bodies = read_bodies(archive.read_bytes())
    spec = bodies["specification"]
    check(spec["cutoff"] == EDITION_LIMIT, "different cutoff")
    eligibility = assess(ROOT.parent, policy)
    previous = basis._resolve(ROOT.parent, eligibility, basis.coverage(), basis._snapshot)
    check(pin(impact.project(previous)) == data["historical"], "different historical findings")
    files, claims, origins = validate_files(spec, eligibility)
    entries = reconcile(data, bodies, previous, claims)
    return dict(original=ROWS, archive=data["archive"], cutoff=EDITION_LIMIT, policy=BUNDLE,
                transfer_review=REVIEW, scope="conditional-development-only",
                sources=origins, artifacts=spec["artifacts"],
                amendments=data["amendments"]["report"], evidence=files, claims=claims,
                findings=entries, pending_subject="21", selection=None, approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(report(*map(Path, sys.argv[1:]))))
