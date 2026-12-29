"""Historical substitution checks using the existing reviewed development controls."""

from commons_engine import digest, encode, parse
from measurement.covariance import propagate
from measurement.linear import calculate
from measurement.sample import summarize
from measurement.specialist import OPERATIONS, inspect
from . import linear_controls, sample_controls
from .ledger import ROOT, rows
from .scope_probe import fingerprint, probe, verified

ORACLE = "b6ce17f040de487ba6447dab4ba8db536f5522a7c223d4ad3f64dbf2ad44a65c"
COVARIANCE = {"covariance", "propagate"}
OPS = set(linear_controls.OPS) | COVARIANCE | sample_controls.SCOPE | set(OPERATIONS)
COMMON = ["measurement/" + m + ".py" for m in ("method", "exact", "expression", "units")]
COMMON += ["research/mixed_grants.py", "schemas/domain/rational.schema.json",
           "schemas/domain/unit-system.schema.json"]
FILES = dict(sample=["measurement/sample.py", "docs/sample.md", "schemas/domain/sample.schema.json"],
             linear=["measurement/linear.py", "docs/linear.md", "schemas/domain/linear.schema.json"],
             specialist=["measurement/specialist.py", "docs/specialist.md",
                         "schemas/domain/specialist.schema.json"])
FILES["covariance"] = FILES["linear"] + ["measurement/covariance.py", "docs/covariance.md",
                                        "schemas/domain/linear-covariance.schema.json"]


def contract(op):
    if op not in OPS:
        raise ValueError("unknown operation")
    group = ("sample" if op in sample_controls.SCOPE else "specialist" if op in OPERATIONS
             else "covariance" if op in COVARIANCE else "linear")
    return dict(operation=op, files=COMMON + FILES[group],
                output="inspection-only" if group == "specialist" else "conditional")


def select(op, key, samples, linear, specialist):
    if op in sample_controls.SCOPE:
        row = samples["controls"][key]
        doc = row["request"]
        if doc["op"] != op or row["expected"]["status"] != "conditional":
            raise ValueError("invalid sample selection")
        data = dict(document=doc, system=None if op == "count" else samples["system"])
    else:
        run = specialist if op in OPERATIONS else linear
        row = run["controls"][f"op/{op}/{key}"]
        if row["answer"]["operation"] != op or row["answer"]["scenario"] != key:
            raise ValueError("invalid scenario selection")
        if op in OPERATIONS:
            data = {name: row[name] for name in ("descriptor", "understood", "decisions")}
        else:
            data = dict(document=row["request"], system=linear["system"])
    if row["matched"] is not True:
        raise ValueError("unmatched source control")
    return data, row["actual"]


def pairs(samples, linear, specialist):
    name = "mixed-grant-oracle.psv"
    if digest((ROOT / name).read_bytes()) != ORACLE:
        raise ValueError("changed selection")
    pairs = {}
    for answer in rows(ROOT, name, "operation original replacement why"):
        op = answer["operation"]
        if op not in OPS or op in pairs:
            raise ValueError("unexpected operation")
        original, expected = select(op, answer["original"], samples, linear, specialist)
        replacement, alternate = select(op, answer["replacement"], samples, linear, specialist)
        if encode(original) == encode(replacement):
            raise ValueError("identical substitution")
        pairs[op] = dict(answer=answer, original=original, replacement=replacement,
                         expected=expected, alternate=alternate)
    if pairs.keys() != OPS:
        raise ValueError("incomplete operation list")
    return pairs


def execute(op, pair):
    visits = []

    def evaluate(raw):
        visits.append(digest(raw))
        case = parse(raw)
        if op in OPERATIONS:
            # The host supplies this reviewed snapshot independently of the descriptor.
            host = pair["original"]
            if encode(case) != encode(host) or case["descriptor"]["operation"] != op:
                raise ValueError("different inspection request")
            doc = encode(case["descriptor"])
            return inspect(doc, digest(doc), decisions=host["decisions"],
                           understood=set(host["understood"]))
        doc = encode(case["document"])
        system = None if case["system"] is None else encode(case["system"])
        if op in COVARIANCE:
            return propagate(doc, digest(doc), system)
        if case["document"]["op"] != op:
            raise ValueError("different operation")
        reader = summarize if op in sample_controls.SCOPE else calculate
        return reader(doc, digest(doc), system)

    result = probe(contract(op), pair["original"], pair["replacement"], evaluate)
    return dict(replay=result, visits=visits)


def matches(op, pair, actual):
    replay = actual["replay"]
    return (actual["visits"] == [fingerprint(pair["original"])]
            and verified(contract(op), pair["original"], pair["replacement"], replay)
            and encode(replay["calculation"]) == encode(pair["expected"]))


def report(samples, linear, specialist):
    controls = {}
    for op, pair in pairs(samples, linear, specialist).items():
        actual = execute(op, pair)
        controls[op] = dict(pair=pair, actual=actual, matched=matches(op, pair, actual))
    return dict(controls=controls, tested=len(controls),
                failed=sum(not row["matched"] for row in controls.values()))
