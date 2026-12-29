"""Replay the independent finite sample answer sheet on synthetic coordinates."""

from fractions import Fraction
from hashlib import sha256
from string import ascii_lowercase
import sys

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.sample import summarize
from .ledger import ROOT, rows

HEADER = "id operation closed scale grain values weights kind estimator p status result reason"
ORACLE = "cc7656f8b492b10019519a598d3015b518ece70f9709e2efec6c30e12f2af81d"
BRANCH = dict(conditional="supported", insufficient="missing", undefined="counterexample",
              invalid="malformed", unsupported="unsupported")
SCOPE = {"count", "sum", "min", "max", "mean", "weighted-mean", "median", "quantile"}
PATHS = {**dict.fromkeys(("s05", "a05", "w13", "m05", "q12"), "/scale"),
         "w07": "/weights/a", "w10": "/weights", "w11": "/weights", "w12": "/weight_kind",
         "q13": "/probability", "q14": "/probability", "q15": "/estimator"}
# Developer trace expectations supplement the independent numerical answers.
# One-based ranks, IDs in stable order and the exact upper contribution.
ORDER = {
    "m01": (2, 3, "dc", "1/2"), "m06": (3, 3, "cc", "0"), "m07": (1, 1, "aa", "0"),
    "q01": (1, 1, "bb", "0"), "q02": (1, 2, "bd", "1/2"), "q03": (1, 2, "bd", "3/4"),
    "q07": (2, 2, "aa", "0"), "q08": (1, 1, "bb", "0"), "q09": (3, 3, "aa", "0"),
    "q10": (1, 1, "aa", "0"), "q11": (2, 2, "cc", "0"),
}


def q(token):
    value = Fraction(token)
    if str(value) != token:
        raise ValueError("unreduced sample literal " + token)
    return dict(numerator=str(value.numerator), denominator=str(value.denominator))


SYSTEM = dict(profile="measurement/affine-units/1", edges=[], units={"u": dict(
    kind="synthetic", basis="local", origin="absolute", dimension={"x": q("1")})})


def reference(name):
    return dict(id=name, revision=1, sha256=sha256(name.encode()).hexdigest())


def table(field):
    tokens = [] if field == "-" else field.split()
    if len(tokens) > len(ascii_lowercase):
        raise ValueError("answer sheet frame too large")
    return {k: dict(status="unknown", reason="synthetic gap") if v == "?" else q(v)
            for k, v in zip(ascii_lowercase, tokens)}


def request(row):
    values = table(row["values"])
    op = row["operation"]
    doc = dict(profile="measurement/sample/1", op=op, eligible=list(values),
               closed={"yes": True, "no": False}[row["closed"]],
               frame=reference("frame"), method=reference("method"))
    if op != "count":
        doc.update(values=values, grain=row["grain"], scale=row["scale"],
                   unit="u", system=digest(encode(SYSTEM)))
    if op == "sum":
        doc.update(additivity=reference("additivity"))
    if op == "weighted-mean":
        doc.update(weighting=reference("weighting"), weight_kind=row["kind"],
                   weights=table(row["weights"]))
    if op == "quantile":
        doc.update(estimator=row["estimator"], probability=q(row["p"]))
    return doc


def grade(doc, expected, actual):
    status = expected["status"]
    if actual.get("status") != status:
        return False
    if status == "conditional":
        if "value" not in actual or encode(actual["value"]) != encode(expected["value"]):
            return False
    elif "value" in actual:
        return False
    if status in ("invalid", "unsupported"):
        return actual.get("diagnostic", "").startswith(expected["path"] + ": ")
    gaps = {"/" + name + "/" + k: x for name in ("values", "weights")
            for k, x in doc.get(name, {}).items() if "status" in x}
    envelope = dict(request=digest(encode(doc)), listed=len(doc["eligible"]), closed=doc["closed"],
                    op=doc["op"], evidence_status="unverified", gaps=gaps)
    if doc["op"] != "count":
        envelope.update({k: doc[k] for k in ("unit", "grain", "scale")})
    if doc["op"] == "weighted-mean":
        envelope["weight_kind"] = doc["weight_kind"]
    if status == "conditional" and doc["op"] == "quantile":
        envelope.update(probability=doc["probability"], estimator=doc["estimator"])
    if status == "conditional" and doc["op"] in ("median", "quantile"):
        envelope.update(expected["order"])
    return all(k in actual and encode(actual[k]) == encode(v) for k, v in envelope.items())


def report(reader=summarize):
    pin = sha256((ROOT / "sample-oracle.psv").read_bytes()).hexdigest()
    if pin != ORACLE:
        raise ValueError("changed sample answers")
    controls = {}
    for row in rows(ROOT, "sample-oracle.psv", HEADER):
        key, op, status = row["id"], row["operation"], row["status"]
        if key in controls or op not in SCOPE or status not in BRANCH:
            raise ValueError("unexpected sample case")
        doc = request(row)
        expected = dict(status=status)
        if status == "conditional":
            expected.update(value=q(row["result"]))
            if op in ("median", "quantile"):
                lo, hi, ids, weight = ORDER[key]
                expected["order"] = dict(ranks=[lo, hi], contributors=list(ids), upper_weight=q(weight))
        elif row["result"] != "-":
            raise ValueError("unexpected answer value")
        if status in ("invalid", "unsupported"):
            expected["path"] = PATHS[key]
        raw = encode(doc)
        try:
            actual = reader(raw, digest(raw), None if op == "count" else encode(SYSTEM))
        except DataError as error:
            actual = dict(status="unsupported" if isinstance(error, UnsupportedOperation) else "invalid",
                          diagnostic=str(error))
        controls[key] = dict(request=doc, expected=expected, actual=actual, explanation=row["reason"],
                             matched=grade(doc, expected, actual))
    if {v["request"]["op"] for v in controls.values()} != SCOPE:
        raise ValueError("incomplete sample scope")
    return dict(scope="development-only", answers_sha256=pin, system=SYSTEM, controls=controls,
                tested=len(controls), failed=sum(not c["matched"] for c in controls.values()))


if __name__ == "__main__":
    result = report()
    sys.stdout.buffer.write(encode(result))
    raise SystemExit(int(bool(result["failed"])))
