"""Compare legacy predictions with an explicit two-location scalar convention."""

import sys

from commons_engine import DataError, UnsupportedOperation, VERSION, digest
from measurement.expression import evaluate
from .ledger import ROOT
from .operation_briefs import static_review
from .scalar_controls import report as scalar_report, wire, fingerprint

PINS = {
    "docs/scalar-diagnostics.md": "01b255f7e4c35226942d1d18d0aaa39ac512536d30cbfad57633b3f5bf909a5a",
    "measurement/expression.py": "3b697eb1988711b3c04d21ded159c2b6bedb8d7c7826408c0cbb91edbc5595a1",
    "docs/expressions.md": "824a813f30280020148e4642a91bc7395c719fdcb4d98ed36148042d24145a94",
    "schemas/domain/expression.schema.json": "8b6de1e793f467c73bff52bd6cd4e1a150e647a66b6c02e5439d956060b3f217",
}
ARITIES = {"abs": 1, "not": 1, "if": 3,
           **dict.fromkeys("add subtract multiply divide power eq lt le gt ge and or".split(), 2)}
KEY = "a: b~/q"
LOCATIONS = dict(root="/result", unselected="/result/args/2", definition="/definitions/a: b~0~1q")


def reject(program, error, message, reader):
    try:
        reader(wire(program), wire({}))
    except (DataError, UnsupportedOperation) as exc:
        if type(exc) is not error or str(exc) != message:
            raise ValueError("different rejection") from exc
        return dict(error=type(exc).__name__, message=str(exc))
    raise ValueError("expected rejection")


def challenge(op, variant, placement, reader):
    arity = ARITIES[op]
    flag = dict(type="boolean", literal=True)
    if variant in ("empty", "extra"):
        args = [] if variant == "empty" else [flag] * (arity + 1)
        reported, inspect = LOCATIONS[placement], LOCATIONS[placement] + "/args"
        error, reason = DataError, "wrong arity"
    else:
        first = LOCATIONS[placement] + "/args/0"
        reported, inspect = first + "/literal", first + "/type"
        payload = True if variant == "future" else False
        args = [dict(type="future", literal=payload)] + [flag] * (arity - 1)
        error, reason = UnsupportedOperation, "type future"
    expr = dict(op=op, args=args)
    program = dict(profile="measurement/expression-scalar/1", definitions={}, parameters={}, result=expr)
    if placement == "unselected":
        program["result"] = dict(op="if", args=[flag, flag, expr])
    if placement == "definition":
        program.update(definitions={KEY: expr}, result=dict(dependency=KEY))
    actual = reject(program, error, reported + ": " + reason, reader)
    return dict(program=program, actual=actual, reported=reported, inspect=inspect)


def report(reader=evaluate):
    if VERSION != "1.1.1" or any(digest((ROOT.parent / name).read_bytes()) != pin
                                for name, pin in PINS.items()):
        raise ValueError("different diagnostic scope")
    baseline = scalar_report()
    previous = static_review(baseline)
    originals = {row["id"]: row for row in baseline["controls"] if row["id"] in previous}
    cases, differences = {}, {}
    for op in ARITIES:
        for placement in LOCATIONS:
            for variant in ("empty", "extra", "future", "different-payload"):
                probe = challenge(op, variant, placement, reader)
                key = "/".join((op, placement, variant))
                cases[key] = probe
                if placement != "root" or variant not in ("empty", "future"):
                    continue
                original = ("arity/" if variant == "empty" else "type/") + op
                row = originals.pop(original)
                prior = previous[original]
                if (row["program"] != probe["program"] or row["inputs"] != {}
                        or row["actual"] != probe["actual"] or not row["matched"]
                        or prior["predicted_class"] != probe["actual"]["error"]
                        or prior["observed_path"] != probe["reported"]
                        or prior["predicted_path"] != probe["inspect"]
                        or prior["row_sha256"] != fingerprint(row)):
                    raise ValueError("unresolved diagnostic difference " + original)
                differences[original] = dict(previous=prior, case=key, result="distinct-locations")
    if originals or len(differences) != 30 or len(cases) != 180:
        raise ValueError("incomplete diagnostic review")
    return dict(scope="candidate-diagnostic-policy", engine=VERSION, sources=PINS,
                historical=differences, cases=cases, protected_decision=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(wire(report()))
