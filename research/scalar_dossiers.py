"""Reconcile scalar development observations. Never select evidence or issue approvals."""

from pathlib import Path
import sys

from commons_engine import VERSION, digest, encode
from . import operation_briefs as briefs, scalar_controls as scalar
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess
from .coverage import coverage
from .dossier_basis import evidence
from .ledger import BRANCHES, ROOT
from .scalar_selection import witness

REPLAY = "e3b85af51268076ea0c02db45094e4ba199237da461a0552c8ff1c4d6dcd540b"
MODELS = {"additive": "add subtract abs", "multiplicative": "multiply divide",
          "power": "power", "order": "eq lt le gt ge", "completion": "and or not",
          "selection": "if"}
BY_OP = {op: "scalar-" + model for model, ops in MODELS.items() for op in ops.split()}


def roles(op, branch, row):
    # The mathematical result, local evaluation convention and authorization
    # are three separate questions. No coordinates here establish unit safety.
    math, limits, host = [], [], []
    if branch == "unauthorized":
        host = ["guard-approval", "guard-refresh", "authority-historical", "authority-receipt"]
    elif branch == "unsupported":
        host = ["authority-extension"]
    elif branch != "malformed":
        actual = row["actual"]
        status = actual["status"]
        if status == "known":
            if op == "if":
                # Both supplied flat successes have an unavailable unchosen branch.
                limits.append(BY_OP[op])
            else:
                math.append(BY_OP[op])
        elif status == "undefined":
            limits.append(BY_OP[op])
        else:
            host.append("guard-exclusion")
            if op in ("and", "or", "not"):
                math.append(BY_OP[op])
            elif op == "if":
                limits.append(BY_OP[op])
        if actual["gaps"]:
            host.append("authority-gaps")
    return dict(mathematical_context=math, limitations=limits, host=host)


def observations(run):
    ordinary = run["scalar"]
    if (VERSION != "1.1.1" or ordinary["engine"] != VERSION or scalar.fingerprint(ordinary) != REPLAY
            or scalar.fingerprint(run["scalar_grants"]) != briefs.SCALAR_GRANTS
            or scalar.fingerprint(run["adverse"]) != briefs.ADVERSE):
        raise ValueError("changed scalar receipt")
    static = briefs.static_review(ordinary)
    raw = {r["id"]: r for r in ordinary["controls"]}
    routes = {}
    for target, branch, key, origin, matched in briefs.checked_scalar(ordinary):
        if not matched or scalar.wire(raw[key]["expected"]) != scalar.wire(raw[key]["actual"]):
            raise ValueError("unmatched scalar trace")
        routes[key] = (target[3:], branch, origin)
    for op, row in run["scalar_grants"]["controls"].items():
        key = "scalar-grant/" + op
        if row["pair"]["answer"]["operation"] != op or not row["matched"]:
            raise ValueError("wrong scalar grant")
        routes[key] = (op, "unauthorized", "independent-answer")
        raw[key] = row
    for name, row in run["adverse"]["controls"].items():
        if "program" not in row:
            continue
        key = "challenge/" + name
        op = row["answer"]["operation"]
        if (row["program"]["result"]["op"] != op or row["answer"]["branch"] != "counterexample"
                or not row["matched"] or encode(row["expected"]) != encode(row["actual"])):
            raise ValueError("unverified scalar challenge")
        routes[key] = (op, "counterexample", "independent-answer")
        raw[key] = row
    if len(raw) != 136 or routes.keys() != raw.keys() or len(static) != 30:
        raise ValueError("incomplete scalar controls")
    return raw, routes, static


def assemble(run, eligibility):
    receipts, routes, static = observations(run)
    ledger = coverage()
    if set(scalar.SCOPE) != BY_OP.keys():
        raise ValueError("changed scalar coverage")
    dossiers, names = {}, set()
    for op in scalar.SCOPE:
        target = "op/" + op
        brief = run["briefs"][target]
        task = ledger[target]
        if task != brief["task"] or not any(r["id"] == BY_OP[op] and r["revision"] == 1
                                             for r in task["claim_links"]):
            raise ValueError("unbound scalar task")
        branches = {}
        for branch in [*BRANCHES, "conflict"]:
            if branch == "conflict":
                requirement, controls = None, brief["conflicts"]
            else:
                entry = brief["branches"][branch]
                requirement, controls = ledger[target + "/" + branch], entry["controls"]
                if entry["requirement"] != requirement:
                    raise ValueError("changed branch obligation")
            cases = {}
            for control in controls:
                key = control["id"]
                if (routes.pop(key, None) != (op, branch, control["origin"])
                        or control["matched"] is not True or control.get("independent_replay") != static.get(key)):
                    raise ValueError("wrong scalar branch")
                row = receipts[key]
                proposed = roles(op, branch, row)
                names.update(n for group in proposed.values() for n in group)
                cases[key] = dict(receipt=scalar.fingerprint(row), origin=control["origin"],
                                  independent_replay=static.get(key), proposed=proposed)
            if not cases:
                raise ValueError("empty scalar branch")
            branches[branch] = dict(requirement=requirement, cases=cases)
        dossiers[op] = dict(task=task, branches=branches, selection=None, protected_decision=None)
    if routes:
        raise ValueError("unreconciled scalar cases")
    nested = witness()
    names.update(nested["premises"])
    sources = dict(run["sources"])
    for path in ["research/dossier_basis.py", "research/scalar_dossiers.py", "research/scalar-dossiers.md",
                 "research/check_eligibility.py", "research/adverse_controls.py",
                 "research/scalar_selection.py", "research/discovery/scalar-pass.md"]:
        sources[path] = digest((ROOT.parent / path).read_bytes())
    return dict(scope="proposal-only", policy=briefs.POLICY, engine=VERSION,
                engine_commit=run["common"]["required_engine_commit"], sces=BUNDLE, cutoff=EDITION_LIMIT,
                dossiers=dossiers, receipts=receipts, sources=sources, tested=len(receipts), nested=nested,
                evidence=evidence("scalar", dict.fromkeys(names, 1), eligibility),
                branches=len(BRANCHES)*len(dossiers), selected_branches=0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(assemble(briefs.report(), assess(ROOT.parent, Path(sys.argv[1])))))
