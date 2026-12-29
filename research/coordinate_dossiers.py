"""Separate finite coordinate calculations from inert specialist descriptions."""

from pathlib import Path
import sys

from commons_engine import VERSION, digest, encode
from . import operation_briefs as briefs
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess
from .coverage import coverage
from .dossier_basis import evidence
from .ledger import BRANCHES, ROOT
from .scalar_controls import fingerprint

PINS = dict(linear="8cb3ce1d1658875cde03dfe6bf015d06452d00c96238baf3d92bfb401d43c3b6",
            specialist="b7db0ef6e9076a2dc42ffb715a7d3b65450bd97fb4a1c127211dce6f7af38301",
            mixed_grants=briefs.MIXED_GRANTS)
MODELS = dict(component="pairing", zip="pairing", dot="contraction", matmul="contraction",
              covariance="matrix", propagate="propagation")
CAUTIONS = {
    ("fit", "missing"): "inference-mar",
    ("fit", "conflict"): "inference-dominance",
    ("specialized-test", "adverse"): "sensitivity-units",
    ("specialized-test", "missing"): "inference-overlap",
    ("simulate", "missing"): "sampling-replay",
}


def roles(op, scenario, branch):
    model, limits = set(), set()
    host = {"guard-trace", "guard-replay", "guard-approval"}
    if op in MODELS:
        if branch == "supported":
            model.add("coordinates-" + MODELS[op])
        if op in ("covariance", "propagate") and scenario in (
                "baseline", "singular", "asymmetric", "indefinite", "missing"):
            limits.add("gum-matrix")
            if scenario == "indefinite":
                model.add("coordinates-matrix")
            if op == "propagate" and branch == "supported":
                model.add("coordinates-matrix")
                limits.update(("gum-propagation", "metrological-correlation"))
        if scenario == "transposed":
            limits.add("coordinates-" + MODELS[op])
    else:
        host.update(("authority-capability", "process-extension"))
        if (op, scenario) in CAUTIONS:
            limits.add(CAUTIONS[op, scenario])
    if branch in ("missing", "counterexample", "conflict"):
        host.add("guard-exclusion")
    if branch == "unsupported":
        host.add("authority-extension")
    if branch == "unauthorized":
        host.update(("process-replay", "process-approval", "authority-historical"))
    return dict(model=sorted(model), limits=sorted(limits), host=sorted(host))


def inventory(op):
    if op in briefs.specialist.OPERATIONS:
        return "specialist", briefs.specialist.BRANCH
    if op in briefs.linear.OPS:
        return "linear", briefs.linear.BRANCH
    return "covariance", briefs.linear.COV_BRANCH


def assemble(run, eligibility):
    if VERSION != "1.1.1" or run["common"]["engine"] != VERSION:
        raise ValueError("unexpected interpreter")
    for family, pin in PINS.items():
        if fingerprint(run[family]) != pin or run[family]["failed"]:
            raise ValueError("changed replay " + family)
    ledger = coverage()
    dossiers, receipts, names = {}, {}, set()
    for op in sorted([*MODELS, *briefs.specialist.OPERATIONS]):
        target = "op/" + op
        brief = run["briefs"][target]
        family, scenarios = inventory(op)
        profile = "research/" + family + "-oracle-review.md"
        if brief["task"] != ledger[target] or brief["profile"] != profile:
            raise ValueError("wrong coordinate or specialist task")
        inert = family == "specialist"
        groups = {}
        for branch in [*BRANCHES, "conflict"]:
            if branch == "conflict":
                requirement, controls = None, brief["conflicts"]
            else:
                entry = brief["branches"][branch]
                requirement = ledger[target + "/" + branch]
                if entry["requirement"] != requirement:
                    raise ValueError("changed branch obligation")
                controls = entry["controls"]
            remaining = {target + "/" + s: s for s, b in scenarios.items() if b == branch}
            if branch == "unauthorized":
                remaining["mixed-grant/" + op] = "substitution"
            cases = {}
            for control in controls:
                key = control["id"]
                if (key not in remaining or control["origin"] != "independent-answer" or
                        control["matched"] is not True or key in receipts):
                    raise ValueError("wrong control binding")
                scenario = remaining.pop(key)
                if branch == "unauthorized":
                    row = run["mixed_grants"]["controls"][op]
                    boundary = "historical-inspection" if inert else "historical-scope"
                    if (control["boundary"] != boundary or
                            control["profile"] != "research/mixed-grant-oracle.md"):
                        raise ValueError("wrong substitution boundary")
                else:
                    row = run["specialist" if inert else "linear"]["controls"][key]
                    if (row["answer"]["operation"] != op or row["answer"]["scenario"] != scenario
                            or not inert and (row["branch"] != branch or row["source"] != family)):
                        raise ValueError("wrong answer")
                    boundary = "inspection-only" if inert else family
                if row["matched"] is not True:
                    raise ValueError("failed control")
                proposal = roles(op, scenario, branch)
                names.update(n for group in proposal.values() for n in group)
                receipts[key] = row
                cases[key] = dict(receipt=fingerprint(row), proposed=proposal, boundary=boundary)
            if remaining:
                raise ValueError("missing required control")
            if cases:
                groups[branch] = dict(requirement=requirement, cases=cases)
        dossiers[op] = dict(task=ledger[target], branches=groups, family=family, profile=profile,
                            selection=None, protected_decision=None)
    if len(dossiers) != 12 or len(receipts) != 84:
        raise ValueError("incomplete coverage")
    sources = dict(run["sources"])
    for name in ("coordinate_dossiers.py", "coordinate-dossiers.md", "dossier_basis.py",
                 "check_eligibility.py", "discovery/coordinates-pass.md"):
        sources["research/" + name] = digest((ROOT / name).read_bytes())
    revisions = {name: 2 if name == "gum-propagation" else 1 for name in names}
    return dict(scope="proposal-only", policy=briefs.POLICY, engine=VERSION,
                engine_commit=run["common"]["required_engine_commit"], sces=BUNDLE, cutoff=EDITION_LIMIT,
                dossiers=dossiers, receipts=receipts, sources=sources, tested=len(receipts),
                system=run["linear"]["system"], evidence=evidence("coordinate", revisions, eligibility),
                branches=len(BRANCHES)*len(dossiers), selected_branches=0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(assemble(briefs.report(), assess(ROOT.parent, Path(sys.argv[1])))))
