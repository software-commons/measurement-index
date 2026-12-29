"""Reconcile the five MI-1 proposal families without transferring approval."""

from collections import Counter
from pathlib import Path
import sys

from commons_engine import VERSION, digest
from . import common_dossiers, coordinate_dossiers, operation_briefs, sample_dossiers
from . import scalar_dossiers, series_dossiers
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess
from .coverage import coverage
from .ledger import BRANCHES, ROOT
from .review_basis import ReviewBasis
from .scalar_controls import fingerprint, wire

# Complete frozen source outputs, before cross-family normalization.
# Changing any artifact needs investigation. Never refresh these in a test.
PINS = {
    "common": "db56fa4f5bff1fbc64a7d12c96b33a65a7f70bcc9a0309664e0de1e0dec47059",
    "sample": "125c3546f6b947f4aa3f1eae08ece053a6b3ba9fd251286a7e8d35f3bc5f9184",
    "scalar": "95fa0ca0390a5ed76c8d18037965bfab85d89af6d68983f3bebe95951bfdc187",
    "series": "92b4a78e5a08e381bb3c96c1fe6980c69f6aec61333944debd1e1dd1e6ddb52b",
    "coordinate": "9bef31bdb19a2be42464a24c9ba013d56f61c1e05a2bbd9630f64b8d6de3ed5f",
}
BRIEF_PIN = "44705542323e2ec10f920c038943bb1d23b7b3affe7c0f54829b1f6ed6fa487c"


def packets(run, eligibility):
    return dict(common=common_dossiers.assemble(run["common"], eligibility),
                sample=sample_dossiers.assemble(run, eligibility),
                scalar=scalar_dossiers.assemble(run, eligibility),
                series=series_dossiers.assemble(run, eligibility),
                coordinate=coordinate_dossiers.assemble(run, eligibility))


def check_sources(run, reports):
    if set(reports) != set(PINS) or fingerprint(run) != BRIEF_PIN:
        raise ValueError("different brief or family inventory")
    sources = dict(run["sources"])
    for name, report in reports.items():
        if fingerprint(report) != PINS[name]:
            raise ValueError("changed proposal " + name)
        if (report["scope"] != "proposal-only" or report["selected_branches"] != 0 or
                report["policy"] != run["required_policy"] or report["sces"] != BUNDLE or
                report["cutoff"] != EDITION_LIMIT):
            raise ValueError("different basis")
        for path, pin in report["sources"].items():
            target = "research/" + path if name == "common" else path
            if sources.setdefault(target, pin) != pin:
                raise ValueError("inconsistent source " + target)
    for name, pin in sources.items():
        if digest((ROOT.parent / name).read_bytes()) != pin:
            raise ValueError("different source " + name)
    return sources


def claim_index(run, reports):
    # Local names resolve only via the supplying packet. Refuse silent revision drift.
    claims, by_family = {}, {}
    for family, report in reports.items():
        if family == "common":
            index = report["claims"]
            records = {**report["raw"]["evidence"], **report["supplement_evidence"]}
        else:
            index, records = report["evidence"]["index"], report["evidence"]["records"]
        by_family[family] = {}
        for name, link in index.items():
            path = link["record"]
            entry = records[path]
            record, pin = entry["record"], entry["sha256"]
            if (record["kind"] != "claim" or name != record["id"] or
                    path != ReviewBasis.identity(record) or run["inventory"]["records"][path] != pin or
                    digest((ROOT.parent / path).read_bytes()) != pin):
                raise ValueError("wrong claim " + name)
            ref = dict(record=path, revision=record["revision"], sha256=pin)
            if claims.setdefault(name, ref) != ref:
                raise ValueError("inconsistent revision " + name)
            by_family[family][name] = path
    return claims, by_family


def groups(family, item):
    if family == "common":
        return {b: {case["control"]: case} for b, case in item["cases"].items()}
    field = "controls" if family == "sample" else "cases"
    return {b: group[field] for b, group in item["branches"].items()}


def reconcile(run, reports):
    sources = check_sources(run, reports)
    claims, local = claim_index(run, reports)
    ledger = coverage()
    operations, controls, discrepancies = {}, {}, {}
    totals = Counter()
    for family, report in reports.items():
        common = family == "common"
        receipts = report["raw"]["controls"] if common else report["receipts"]
        pending, used = set(receipts), set()
        for name, item in report["dossiers"].items():
            target = name if common else "op/" + name
            # The common report also contains empty placeholders for other routes.
            if common and not item["cases"]:
                if ledger[target]["owner"] == "common":
                    raise ValueError("missing common operation")
                continue
            brief = run["briefs"][target]
            task = ledger[target]
            if (target in operations or task != brief["task"] or
                    (task["owner"] == "common") != common or not common and item["task"] != task):
                raise ValueError("incorrect operation assignment")
            if any(obj[field] is not None for obj in (item, brief)
                   for field in ("selection", "protected_decision")):
                raise ValueError("unexpected decision")
            opening = item.get("opening_constraints", [])
            used.update(opening)
            branches = {}
            cases = groups(family, item)
            if set(cases) != set(BRANCHES) | ({"conflict"} if brief["conflicts"] else set()):
                raise ValueError("incorrect branch inventory")
            for branch, rows in cases.items():
                obligation = None if branch == "conflict" else target + "/" + branch
                if obligation:
                    entry = brief["branches"][branch]
                    if (entry["requirement"] != ledger[obligation] or
                            not common and item["branches"][branch]["requirement"] != ledger[obligation]):
                        raise ValueError("wrong branch requirement")
                    expected = entry["controls"]
                else:
                    expected = brief["conflicts"]
                if not rows or len(rows) != len(expected) or set(rows) != {c["id"] for c in expected}:
                    raise ValueError("unreconciled group " + target)
                branches[branch] = dict(obligation=obligation, cases=sorted(rows))
                for control in expected:
                    key = control["id"]
                    row = rows[key]
                    if (key in controls or key not in pending or control["matched"] is not True or
                            receipts[key]["matched"] is not True or fingerprint(receipts[key]) != row["receipt"]):
                        raise ValueError("incorrect or repeated receipt " + key)
                    pending.remove(key)
                    for refs in row["proposed"].values():
                        used.update(refs)
                    origin = control["origin"]
                    totals[origin] += 1
                    if origin == "developer":
                        discrepancies[key] = control["independent_replay"]
                    controls[key] = dict(operation=target, branch=branch, family=family,
                                         receipt=row["receipt"], origin=origin,
                                         profile=control.get("profile", brief["profile"]),
                                         boundary=row.get("boundary", control.get("boundary")),
                                         proposed=row["proposed"])
            operations[target] = dict(family=family, task=task, branches=branches,
                                      opening_constraints=opening, selection=None, protected_decision=None)
        if pending or used != set(local[family]):
            raise ValueError("unused receipt or claim " + family)

    if (operations.keys() != run["briefs"].keys() or len(operations) != 70 or
            sum(len(d["branches"]) - ("conflict" in d["branches"]) for d in operations.values()) != 420 or
            len(controls) != run["tested"] or run["ungraded"] or run["failed"] or
            totals != {"independent-answer": 543, "developer": 30}):
        raise ValueError("incomplete operation review")
    auxiliary = {"op/" + k: fingerprint(v) for k, v in reports["sample"]["conflicts"].items()}
    direct = sorted(k for k, d in operations.items() if "conflict" in d["branches"])
    absent = sorted(operations.keys() - set(direct) - auxiliary.keys())
    return dict(scope="proposal-only", sources=sources, reports=PINS, briefs=BRIEF_PIN, claims=claims,
                engine=VERSION, engine_commit=run["common"]["required_engine_commit"],
                sces=BUNDLE, policy=run["required_policy"], cutoff=EDITION_LIMIT,
                operations=operations, controls=controls, origins=dict(totals),
                discrepancies=discrepancies, conflicts=dict(direct=direct, developer=auxiliary, absent=absent),
                tested=len(controls), selected_branches=0, approved_operations=0)


def report(policy):
    run = operation_briefs.report()
    return reconcile(run, packets(run, assess(ROOT.parent, policy)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(wire(report(Path(sys.argv[1]))))
