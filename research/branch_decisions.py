"""Resolve all five reviews against the exact pre-seal register."""
from collections import Counter
from pathlib import Path
import sys

from commons_engine import digest, encode

from .ledger import BRANCHES
from .projection_review import REGISTER, pinned
from .common_assessment import REPLAY

PINS = {
    "common": "efe8705efd5137493902467d1da69079994b84cfa55f6869c37d5355245b757d",
    "sample": "1cd05029357a4b9146b9112df3c2287eda7bcd1e10f04e3f20e92fef55e885c0",
    "scalar": "d507a03574eebfd7ef50b2f93bd269e9aa34135dc72b693cce7130eee2a82f42",
    "coordinate": "efd0663b76bdc96c425ec0e05cc33d3146bc298e29c31cd102f4f4736889c226",
    "series": "cef096057825a965737a0754c16d9191407d5560945db30766522079b5cbf8ca",
}


def join(register, projection, reports):
    if (digest(encode(register)) != REGISTER or digest(encode(projection)) != REPLAY or
            reports.keys() != PINS.keys()):
        raise ValueError("unexpected review inputs")
    cases, changes = {}, {}
    for family, report in reports.items():
        if digest(encode(report)) != PINS[family] or report["approval"] is not None:
            raise ValueError("different assessment " + family)
        for key, row in report["decisions"].items():
            control = register["controls"][key]
            common = family == "common"
            review = row["control"] if common else row
            receipt = row["synthetic"] if common else row["receipt"]
            if (key in cases or control["family"] != family or key != review["control"]
                    or control["receipt"] != receipt or review["decision"] not in ("accept", "narrow")):
                raise ValueError("unresolved decision " + key)
            roles = row["roles"]
            proposed = control["proposed"]
            if roles.keys() != proposed.keys() or any(not set(roles[g]) <= set(proposed[g]) for g in roles):
                raise ValueError("unexpected role addition " + key)
            removed = {label: group for group in proposed for label in proposed[group] if label not in roles[group]}
            restrictions = row.get("restrictions", {})
            if not common and removed.keys() != restrictions.keys():
                raise ValueError("unexplained restriction " + key)
            if removed:
                changes[key] = {k: dict(original=v, limit=restrictions.get(k, "synthetic-only"))
                                for k, v in removed.items()}
            cases[key] = dict(family=family, operation=control["operation"], branch=control["branch"],
                              decision=review["decision"], origin=control["origin"],
                              receipt=receipt, assessment=digest(encode(row)))
    if cases.keys() != register["controls"].keys():
        raise ValueError("incomplete control decisions")
    operations = {}
    seen = set()
    for slot, item in register["operations"].items():
        binding = projection["bindings"][slot]
        branches = {}
        for branch, plan in item["branches"].items():
            if not plan["cases"]:
                raise ValueError("empty branch")
            for key in plan["cases"]:
                row = cases[key]
                if key in seen or row["branch"] != branch or row["operation"] != slot:
                    raise ValueError("unmatched branch " + key)
                seen.add(key)
            branches[branch] = plan["cases"]
        extra = binding["supplemental_conflict"]
        if (set(branches) - {"conflict"} != set(BRANCHES) or
                ("conflict" in branches) == (extra is not None)):
            raise ValueError("missing or duplicate conflict path")
        operations[slot] = dict(record=binding["record"], branches=branches,
                                supplement=digest(encode(extra)) if extra else None,
                                premises=item["task"]["premises"])
    if seen != cases.keys() or len(cases) != 573 or len(operations) != 70:
        raise ValueError("uncovered operation")
    return dict(scope="pre-seal-roles-only", register=REGISTER, projection=REPLAY,
                reports=PINS.copy(), operations=operations, controls=cases,
                decisions=dict(Counter(r["decision"] for r in cases.values())),
                diagnostics=register["discrepancies"], omitted_roles=changes, selection=None, approval=None)


if __name__ == "__main__":
    folder, = map(Path, sys.argv[1:])
    report = join(pinned(folder / "operation-reconciliation.json", REGISTER),
                  pinned(folder / "projection-review.json", REPLAY),
                  {key: pinned(folder / (key + "-assessment.json"), pin) for key, pin in PINS.items()})
    sys.stdout.buffer.write(encode(report))
