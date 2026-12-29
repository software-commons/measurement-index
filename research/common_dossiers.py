"""Proposed common evidence bindings. No factual selection or approval."""

import json
from pathlib import Path
import sys

from commons_engine import Engine, VERSION, digest, encode

from . import common_controls as common
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess, require_editions
from .coverage import coverage
from .ledger import BRANCHES, ROOT
from .review_basis import ReviewBasis

REPLAY = "753a67b378672e8673e73611035c4c1552140dbe010bc500d6ef077c98527b21"
POLICY = "efaa64cf272f219f03ea78433f0db3d05182d8a3"
KINDS = {"get", "search", "compare", "traverse", "dependencies", "filter", "rule"}
PRECONDITIONS = {
    "malformed": ["guard-arguments"],
    "unsupported": ["authority-capability", "authority-extension"],
    "missing": ["guard-exclusion"],
    "conflict": ["guard-exclusion"],
    "unauthorized": ["guard-exclusion"],
}
FILES = ("common_dossiers.py", "common_controls.py", "common_cases.py", "common_example.py",
         "common-answers.json", "common-review.md", "common-dossiers.md", "ledger.py",
         "operations.psv", "coverage.py", "claim-links.psv", "review_basis.py",
         "check_eligibility.py", "packet.py", "charter.md")


def fingerprint(value):
    return digest(encode(value))


def roles(kind, branch):
    """Separate normative constraints from the result of a synthetic observation."""
    controls = PRECONDITIONS.get(branch, ["authority-" + kind]).copy()
    if kind == "traverse" and branch == "counterexample":
        controls.append("authority-external")
    if kind == "rule" and branch == "counterexample":
        controls.append("guard-decisive")
    if ((kind == "filter" and branch in ("supported", "counterexample")) or
            (kind in ("rule", "compare") and branch == "counterexample")):
        controls.append("authority-gaps")
    # A rejected load or request has no successful result envelope.
    rejection = branch in ("malformed", "unsupported") or (
        branch == "counterexample" and kind in ("get", "dependencies"))
    envelope = [] if rejection else ["guard-trace", "guard-approval"]
    host = ["guard-canonical", "guard-replay"]
    if branch == "unauthorized":
        host.extend(["authority-receipt", "authority-historical", "guard-refresh"])
    return dict(controlling=controls, response=envelope, host=host)


def source_index(run):
    entries = run["evidence"]
    index = {}
    for name, entry in entries.items():
        record = entry["record"]
        if ReviewBasis.identity(record) != name:
            raise ValueError("changed evidence identity")
        raw = (ROOT.parent / name).read_bytes()
        if digest(raw) != entry["sha256"] or encode(json.loads(raw)) != encode(record):
            raise ValueError("changed evidence record")
        if record["kind"] != "claim":
            continue
        if record["revision"] != 1:
            raise ValueError("unreviewed claim revision")
        index[record["id"]] = dict(record=name, conditions=record["conditions"],
                                   limitations=record["limitations"], revalidation=record["revalidation"],
                                   sources=[])
    for name, entry in entries.items():
        edge = entry["record"]
        if edge["kind"] != "dependency":
            continue
        target = index[edge["claim"]["id"]]
        source = ReviewBasis.identity(edge["basis"])
        item = entries[source]["record"]
        if (target["record"] != ReviewBasis.identity(edge["claim"]) or
                edge["relation"] != "support" or item["kind"] != "source" or
                item["id"] != "commons-interpretation-1" or item["revision"] != 2 or
                POLICY not in item["locator"]):
            raise ValueError("unexpected common authority")
        target["sources"].append(dict(edge=name, record=source, citation=edge["citation"],
                                      locator=item["locator"], reuse=item["reuse"],
                                      preservation=item["preservation_limit"],
                                      revalidation=item["revalidation"]))
    if any(not v["sources"] for v in index.values()):
        raise ValueError("unsourced common authority")
    return index


PREDICATES = {
    "op/get/supported": ["predicate-observation"],
    "op/rule": ["predicate-conjunction-input"],
    **{f"op/{kind}/{branch}": ["predicate-integer-order"] +
       (["predicate-conjunction"] if kind == "rule" else [])
       for kind in ("rule", "filter") for branch in ("supported", "counterexample")},
}


def supplement(ledger):
    basis = ReviewBasis()
    claims = {}
    for key, task in ledger.items():
        links = [x for x in task.get("claim_links", []) if x["id"].startswith("predicate-")]
        if [(x["id"], x["revision"]) for x in links] != [(n, 1) for n in PREDICATES.get(key, [])]:
            raise ValueError("changed predicate mapping")
        for link in links:
            claims[link["id"]] = dict(kind="claim", id=link["id"], revision=1)
    if not PREDICATES.keys() <= ledger.keys():
        raise ValueError("missing predicate obligation")
    entries = basis.collect(claims.values())
    return entries, basis.artifacts(entries)


def assemble(run, eligibility):
    if fingerprint(run) != REPLAY:
        raise ValueError("changed common replay")
    index = source_index(run)
    ledger = coverage()
    extra, artifacts = supplement(ledger)
    index.update(source_index(dict(evidence=extra)))
    eligible, editions = eligibility
    required = {("claim", name, 1) for name in index}
    if required - set(eligible):
        raise ValueError("ineligible common premise")
    require_editions(editions, required)
    ops = {k for k, row in ledger.items() if k.startswith("op/") and k.count("/") == 1}
    if {k[3:] for k in ops if ledger[k]["owner"] == "common"} != KINDS:
        raise ValueError("changed common inventory")
    branches = [*BRANCHES, "conflict"]
    expected = {f"op/{op}/{b}" for op in KINDS for b in branches}
    if (run["controls"].keys() != expected or run["tested"] != len(expected)
            or run["failed"] or run["selection"] is not None or run["engine"] != VERSION
            or VERSION != "1.1.1" or run["required_engine_commit"] != common.ENGINE):
        raise ValueError("unexpected common replay")
    dossiers = {}
    for op in sorted(ops):
        task = ledger[op]
        item = dossiers[op] = dict(question=task["decision"], requirement=task["required"],
                                   challenge=task["test"], route=task["owner"],
                                   scientific_premises=task["premises"],
                                   operation_leads=task.get("claim_links", []),
                                   cases={}, selection=None, protected_decision=None)
        if task["owner"] != "common":
            continue
        kind = op[3:]
        item["opening_constraints"] = PREDICATES.get(op, []).copy()
        for branch in branches:
            case = op + "/" + branch
            row = run["controls"][case]
            request = row["request"]
            doc = request["document"]
            name = request["operation"]
            rule = doc["rules"]["operations"][name]
            if (row["matched"] is not True or not common.grade(case, request, row["expected"], row["actual"])
                    or rule["kind"] != ("unfamiliar" if branch == "unsupported" else kind)):
                raise ValueError("wrong common result")
            uses = roles(kind, branch)
            if case in PREDICATES and kind in ("filter", "rule"):
                threshold = {"lte": [{"input": "minimum"}, {"field": "revision"}]}
                expression = threshold if kind == "filter" else {"all": [threshold, {"field": "shared"}]}
                if (rule["expression"] != expression or rule["inputs"] != {"minimum": "integer"}
                        or doc["schema"]["fields"]["revision"] != "integer"):
                    raise ValueError("changed predicate context")
            refs = {ref["id"]: ref for ref in row["claims"]}
            if (len(refs) != len(row["claims"]) or
                    any(ReviewBasis.identity(ref) != index[label]["record"] for label, ref in refs.items())):
                raise ValueError("changed common reference")
            used = {label for group in uses.values() for label in group}
            if used - refs.keys():
                raise ValueError("missing consequence premise")
            uses["controlling"].extend(PREDICATES.get(case, []))
            item["cases"][branch] = dict(
                control=case, obligation=row["obligation"], receipt=fingerprint(row),
                document=fingerprint(doc), schema=fingerprint(doc["schema"]),
                rules=fingerprint(doc["rules"]), operation=fingerprint(rule),
                arguments=fingerprint(request["arguments"]), status=row["actual"]["status"],
                interpretation=row["expected"]["reason"], proposed=uses,
                other_leads=sorted(refs.keys() - used))
            if branch == "supported":
                description = Engine(doc, sha256=fingerprint(doc)).describe()
                item.update(name=name, profile=description["operations"][name],
                            scope=description["coverage"], dataset=doc["dataset"],
                            edition=doc["edition"], source=doc["source"])
    return dict(scope="proposal-only", policy=POLICY, sces=BUNDLE, cutoff=EDITION_LIMIT,
                supplement_evidence=extra, supplement_artifacts=artifacts,
                sources={name: digest((ROOT / name).read_bytes()) for name in FILES},
                dossiers=dossiers, claims=index, raw=run, operations=len(ops),
                mapped_operations=len(KINDS), mapped_branches=len(KINDS)*len(BRANCHES),
                additional_conflicts=len(KINDS), selected_branches=0)


def report(policy):
    return assemble(common.report(), assess(ROOT.parent, policy))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(report(Path(sys.argv[1]))))
