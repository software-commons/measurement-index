"""MI-1 evidence inputs for candidate review. Never write an active selection."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from . import decision_basis, operation_reconciliation as joint, reference_replay
from .check_eligibility import BUNDLE, DISCOVERY_ONLY, EDITION_LIMIT, assess, require_editions
from .coverage import coverage
from .impact import project
from .ledger import ROOT, SUBJECTS
from .reference_inventory import check_premises
from .review_basis import ReviewBasis, inventory
from .scalar_controls import fingerprint, wire

REGISTER = "9b48bd04cc811d3571a98379acf17ba4447aad8a6e25e164b99e53be31107139"
REFERENCES = "0ecd62f0221054885af774b59f2b8f1f678bb0b5807cc3b34be625924e10805e"
INVESTIGATIONS = "f30756129826168a5ed7ed093fce3ff70f9690a07d1cc3c2541b499c12f58b99"
RESERVED = {"21", "search/process", "search/governance"}


def assignments(ledger, register, references):
    if fingerprint(register) != REGISTER:
        raise ValueError("different operation register")
    if (fingerprint(references) != REFERENCES or references["failed"] or len(references["cases"]) != 38 or
            references["selection"] is not None or references["qualification"] is not None):
        raise ValueError("incomplete reference replay")
    scope = project(ledger)
    tasks = scope["obligations"]
    if (fingerprint(scope) != INVESTIGATIONS or
            {k for k in scope["open"] if not k.startswith(("op/", "ref/"))} != RESERVED):
        raise ValueError("different pre-seal scope")
    usage = defaultdict(list)
    pins = {}

    def use(name, rev, pin, **details):
        key = ("claim", name, rev)
        if pins.setdefault(key, pin) != pin:
            raise ValueError("different bytes for one revision")
        usage[key].append(details)

    for subject in sorted(SUBJECTS):
        row = tasks[subject]
        for path, claim in sorted(row["leads"].items()):
            if (path != ReviewBasis.identity(claim) or claim["evidence"] != "supported" or
                    claim["verification"] != "independently-reviewed"):
                raise ValueError("unsupported subject link")
            use(claim["id"], claim["revision"], claim["sha256"],
                subject=subject, basis=row["basis"], use=claim["use"])
    for op, row in sorted(register["operations"].items()):
        for label in row["opening_constraints"]:
            claim = register["claims"][label]
            use(label, claim["revision"], claim["sha256"], operation=op, role="opening")
    for key, row in sorted(register["controls"].items()):
        for role, labels in sorted(row["proposed"].items()):
            for label in labels:
                claim = register["claims"][label]
                use(label, claim["revision"], claim["sha256"], operation=row["operation"],
                    branch=row["branch"], role=role, control=key)
    if {"ref/" + k for k in references["candidates"]} != {k for k in tasks if k.startswith("ref/")}:
        raise ValueError("different reference set")
    for name, row in sorted(references["candidates"].items()):
        target = "ref/" + name
        deps = [op[3:] for op in tasks[target]["direct"] if op.startswith("op/") and op.count("/") == 1]
        if deps != row["operations"] or row["admission"] != "inspection-only":
            raise ValueError("different reference scope")
        for entry in row["evidence"]:
            claim = entry["claim"]
            use(claim["id"], claim["revision"], claim["sha256"],
                reference=target, definition=row["sha256"], use=entry["use"])
    for case in references["cases"].values():
        if case["matched"] is not True or case["definition"] != references["candidates"][case["reference"]]["sha256"]:
            raise ValueError("unmatched reference control")
    return usage, pins, scope


def assemble(ledger, register, references, eligibility):
    usage, pins, scope = assignments(ledger, register, references)
    keys = set(usage)
    if len({k[1] for k in keys}) != len(keys):
        raise ValueError("ambiguous claim edition")
    eligible, editions = eligibility
    if keys & DISCOVERY_ONLY or keys - set(eligible) or set(eligible) - keys != DISCOVERY_ONLY:
        raise ValueError("unaccounted or ineligible evidence")
    require_editions(editions, keys)
    check_premises(references["candidates"], eligible, editions)
    basis = ReviewBasis()
    entries = basis.collect(dict(kind=kind, id=name, revision=rev) for kind, name, rev in sorted(keys))
    claims, records = {}, {}
    for path, entry in sorted(entries.items()):
        item = entry["record"]
        records[path] = entry["sha256"]
        if item["kind"] != "claim":
            continue
        key = item["kind"], item["id"], item["revision"]
        if key not in keys or pins[key] != entry["sha256"]:
            raise ValueError("missing or changed premise " + path)
        claims[path] = dict(uses=usage[key], disposition=basis.identity(basis.dispositions[path]),
                            dependencies=sorted(basis.identity(x) for x in basis.edges[path]))
    if len(claims) != len(keys):
        raise ValueError("incomplete claim graph")
    artifacts = basis.artifacts(entries)
    excluded = {}
    discovery = {basis.identity(dict(kind=k, id=n, revision=r)) for k, n, r in DISCOVERY_ONLY}
    history = {path for task in scope["obligations"].values() for path in task["historical"]}
    manifest = inventory()
    for name, entry in sorted(manifest["records"].items()):
        if not name.startswith("sces/records/claim/") or name in claims:
            continue
        excluded[name] = dict(sha256=entry, reason="discovery-only" if name in discovery else "superseded")
    if (excluded.keys() != discovery | history or discovery & history or
            len(claims) + len(excluded) != manifest["claims"]):
        raise ValueError("unclassified exclusion")
    if (any(manifest["records"][name] != pin for name, pin in records.items()) or
            any(manifest["artifacts"][name]["sha256"] != row["sha256"] for name, row in artifacts.items())):
        raise ValueError("changed record during review")
    return dict(scope="pre-seal-review-only", sces=BUNDLE, cutoff=EDITION_LIMIT, policy=register["policy"],
                engine=register["engine_commit"], operations=REGISTER, references=REFERENCES,
                investigations=INVESTIGATIONS, reserved=sorted(RESERVED), open=len(scope["open"]),
                claims=claims, records=records, artifacts=artifacts, excluded=excluded,
                counts=dict(Counter(entry["record"]["kind"] for entry in entries.values())),
                selection=None, approval=None)


def report(policy):
    eligibility = assess(ROOT.parent, policy)
    ledger = decision_basis._resolve(ROOT.parent, eligibility, coverage(), decision_basis._snapshot)
    run = joint.operation_briefs.report()
    register = joint.reconcile(run, joint.packets(run, eligibility))
    return assemble(ledger, register, reference_replay.replay(), eligibility)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(wire(report(Path(sys.argv[1]))))
