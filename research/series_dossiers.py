"""Case-by-case review proposals for the ten eight-case families."""

from pathlib import Path
import sys

from commons_engine import VERSION, digest, encode
from . import operation_briefs as briefs, series
from .check_eligibility import BUNDLE, EDITION_LIMIT, assess
from .coverage import coverage
from .dossier_basis import evidence
from .ledger import BRANCHES, ROOT, rows
from .scalar_controls import fingerprint

MANIFEST = "series-replays.psv"
FROZEN = "ab4f93ebb65755227a005dbc27b0e1f6518aedf4d89165e474dffecff2c17066"
FAMILIES = dict(quantity=briefs.quantity, membership=briefs.membership, access=briefs.access,
                diff=briefs.diff, trace=briefs.trace, **briefs.SCOPED)

# The keys in each family are exact oracle IDs. Limits never authorize a result.
MODELS = {
    "quantity": {
        "D1 D2": "scalar-additive", "P1 P2 C1 C2": "series-conversion",
        "L1 L2": "scalar-multiplicative", "R1": "scalar-additive"},
    "membership": {
        "U1 U2 I1 I2 D1 D2 P1 P2": "series-membership finite-share",
        "U4 I4 D4 P4": "series-membership"},
    "bounds": {"B1": "scalar-power", "P1": "scalar-additive", "P2": "scalar-multiplicative"},
    "history": {"I1 I2 I3": "finite-union", "D1 D2": "scalar-additive"},
    "order": {
        "R1 R2 R3 R8": "series-containment",
        "G1 G2 G3 G8": "series-containment",
        "P1 P2 P3": "series-dominance composite-dominance"},
    "binding": {
        "M1 M2": "series-normalization aggregate-fixed-weights",
        "C1": "scalar-order", "C2 C3": "series-conversion scalar-order"},
    "trace": {"E1 E2 E3": "authority-rule", "E4": "authority-compare"},
}

LIMITS = {
    "quantity": {
        "D3": "scalar-additive", "P3 C5 C8": "series-conversion",
        "L3": "target-kind", "C3": "target-dimension si-torque-energy",
        "C4": "target-kind", "R1 R2 R3": "prov-usage"},
    "membership": {"U3 I3 D3 P3": "finite-share",
                   "U8 I8 D8 P8": "series-membership"},
    "bounds": {"B2 B3": "scalar-additive", "P3": "scalar-additive",
               "P5": "scalar-power", "P6": "scalar-multiplicative"},
    "history": {"S1 S2 S3": "prov-influence", "I1 I2 I3": "finite-exposure",
                "D3": "timing-events"},
    "mapping": {"L1 L2 L3 L8": "vim-nominal-property stevens-nominal",
                "O1 O2 O3 O4 O8": "stevens-ordinal vim-ordinal-quantity"},
    "order": {"G1 G2 G3 G4 G8 P1 P2 P3 P4 P5 P8": "composite-orientation"},
    "binding": {"M1 M2": "composite-range composite-offset", "M3": "scalar-additive",
                "A1 A2 A3 A4 A6 A8 C1 C2 C3 C4 C6 C8": "vim-measurand",
                "C1 C2 C3": "metrological-reference metrological-pairs"},
}


def select(table, family, key):
    return sorted({name for keys, names in table.get(family, {}).items()
                   if key in keys.split() for name in names.split()})


def host(family, key, branch):
    # Host duties concern later affirmative use, even if the example stops earlier.
    result = {"guard-replay", "guard-trace"}
    if branch == "unauthorized":
        result.update(("process-approval", "guard-approval"))
        if family not in ("trace", "diff", "access"):
            result.add("process-replay")
    if branch == "unsupported":
        result.add("authority-extension")
    if branch in ("missing", "conflict"):
        result.add("guard-exclusion")
    if family == "access":
        result.update(("guard-approval", "process-approval", "guard-canonical"))
        if key in ("D6", "C6", "O6", "C3"):
            result.update(("authority-capability", "process-extension"))
        if key in ("D1", "D2", "C1", "O1"):
            result.add("authority-historical")
        if key == "C7":
            result.add("authority-receipt")
    if family == "diff":
        result.update(("process-reference", "process-rebind", "process-omission"))
    if family == "trace":
        result.add("guard-canonical")
        if key in ("E2", "E4"):
            result.add("authority-gaps")
        if key == "E2":
            result.add("guard-decisive")
        if key in ("E7", "C7"):
            result.update(("process-withdrawal", "guard-refresh"))
        if key[0] == "C":
            result.add("authority-capability")
    if family == "binding" and key in ("A3", "A4", "A8", "C4", "C8"):
        result.add("guard-exclusion")
    return sorted(result)


def check_table(records):
    if digest((ROOT / MANIFEST).read_bytes()) != FROZEN:
        raise ValueError("changed series manifest")
    pending = set(FAMILIES)
    for row in rows(ROOT, MANIFEST, "family operations controls replay_sha256"):
        family = row["family"]
        if family not in pending:
            raise ValueError("unexpected family")
        pending.remove(family)
        module, run = FAMILIES[family], records[family]
        if (list(module.OPS.values()) != row["operations"].split() or
                fingerprint(run) != row["replay_sha256"] or run["failed"] or
                run["tested"] != int(row["controls"]) or run["tested"] != 8*len(module.OPS)):
            raise ValueError("changed replay " + family)
    if pending or set(MODELS).union(LIMITS) - FAMILIES.keys():
        raise ValueError("incomplete series inventory")
    for table in (MODELS, LIMITS):
        for family, groups in table.items():
            for keys in groups:
                for key in keys.split():
                    if family + "-" + key not in records[family]["controls"]:
                        raise ValueError("unbound series premise")


def boundary(family, row):
    key = row["answer"]["id"]
    if family == "access":
        return briefs.access.boundary(key)
    if family == "diff":
        return "inspection-only"
    if family == "trace":
        return row["actual"]["phase"]
    if family == "binding":
        return briefs.binding.boundary(key)
    if key.endswith("7"):
        return "historical-scope"
    if family == "quantity":
        return "unit-system" if "args" in row["request"] else "quantity-method"
    if family == "bounds":
        return "scalar-expression" if "program" in row["request"] else "exact-arithmetic"
    if (family, key) in (("history", "S4"), ("mapping", "L4")):
        return "host-only"
    if family == "mapping" and key in ("O4", "O8"):
        return "mapped-judgment"
    return row["answer"]["operation"]


def assemble(run, eligibility):
    check_table(run)
    if VERSION != "1.1.1" or run["common"]["engine"] != VERSION:
        raise ValueError("unexpected interpreter")
    ledger = coverage()
    dossiers, receipts, names = {}, {}, set()
    for family, module in FAMILIES.items():
        for prefix, operation in module.OPS.items():
            target = "op/" + operation
            brief = run["briefs"][target]
            if operation in dossiers or brief["task"] != ledger[target]:
                raise ValueError("wrong series task")
            groups = {}
            for branch in [*BRANCHES, "conflict"]:
                if branch == "conflict":
                    requirement, controls = None, brief["conflicts"]
                else:
                    entry = brief["branches"][branch]
                    requirement = ledger[target + "/" + branch]
                    if entry["requirement"] != requirement:
                        raise ValueError("changed series obligation")
                    controls = entry["controls"]
                remaining = {prefix + str(i) for i, b in enumerate(series.BRANCHES, 1) if b == branch}
                cases = {}
                for control in controls:
                    key = control["id"]
                    row = run[family]["controls"][key]
                    answer = row["answer"]
                    local = answer["id"]
                    if (local not in remaining or key != family + "-" + local or
                            answer["operation"] != operation or answer["branch"] != branch or
                            control["origin"] != "independent-answer" or control["matched"] is not True or
                            row["matched"] is not True or key in receipts):
                        raise ValueError("wrong series binding")
                    remaining.remove(local)
                    proposals = dict(context=select(MODELS, family, local), limits=select(LIMITS, family, local),
                                     host=host(family, local, branch))
                    names.update(n for group in proposals.values() for n in group)
                    receipts[key] = row
                    stage = boundary(family, row)
                    if control.get("boundary", stage) != stage:
                        raise ValueError("changed interpretation boundary")
                    cases[key] = dict(receipt=fingerprint(row), proposed=proposals, boundary=stage)
                if remaining:
                    raise ValueError("missing series case")
                groups[branch] = dict(requirement=requirement, cases=cases)
            dossiers[operation] = dict(task=ledger[target], branches=groups, family=family,
                                       profile="research/" + family + "-oracle.md",
                                       selection=None, protected_decision=None)
    if len(dossiers) != 28 or len(receipts) != 224:
        raise ValueError("incomplete series coverage")
    sources = dict(run["sources"])
    for name in ("series_dossiers.py", "series-dossiers.md", MANIFEST, "dossier_basis.py",
                 "check_eligibility.py", "discovery/series-pass.md"):
        sources["research/" + name] = digest((ROOT / name).read_bytes())
    return dict(scope="proposal-only", policy=briefs.POLICY, engine=VERSION,
                engine_commit=run["common"]["required_engine_commit"], sces=BUNDLE, cutoff=EDITION_LIMIT,
                dossiers=dossiers, receipts=receipts, sources=sources, tested=len(receipts),
                evidence=evidence("series", dict.fromkeys(names, 1), eligibility),
                branches=len(BRANCHES)*len(dossiers), selected_branches=0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    sys.stdout.buffer.write(encode(assemble(briefs.report(), assess(ROOT.parent, Path(sys.argv[1])))))
