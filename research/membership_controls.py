"""Finite membership development replay against a separately pinned answer sheet."""

from hashlib import sha256

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.population import PROFILE, account
from .ledger import ROOT, rows
from .scope_probe import fingerprint, probe, verified

ORACLE = "b2f8e8ff06e07fd20e557bac9f9eb24b6c22636ad3ac8f51e69c84e0c818518c"
OPS = dict(U="union", I="intersection", D="difference", P="partition")
BRANCHES = ("supported", "supported", "counterexample", "missing", "malformed",
            "unsupported", "unauthorized", "conflict")
FILES = ["measurement/population.py", "measurement/expression.py", "measurement/exact.py",
         "docs/populations.md", "schemas/domain/population.schema.json"]
ROLES = ("assignment", "sampling", "inference", "cluster", "replication")
FIRST = dict(U="abc", I="b", D="a", P="ab")
SECOND = dict(U="abc", I="", D="", P="")
MISSING = dict(U="ab?cd", I="a?b", D="a?bc", P="ab?c")


def parts(s):
    known, _, pending = s.partition("?")
    return dict(included=list(known), pending=list(pending))


def predicate(key, text):
    sets = parts(text)
    return dict(id=key, rule="rule-" + key, op="predicate", **sets,
                excluded=sorted(set("abcd") - set(text)))


def request(k):
    f, n = k
    a, b = {"U2": ("a?b", "bc"), "I2": ("a?c", "b"), "D2": ("ab", "universe"),
            "P2": ("", None), "U4": ("a?bc", "b?d"), "I4": ("ab?c", "a?bd"),
            "D4": ("ab?cd", "d?b"), "P4": ("ab?c", None)}.get(k, ("ab", "bc"))
    sets = [predicate("A", a)]
    if n == "8":
        sets[0]["pending"].append("a")
    if f != "P" and b != "universe":
        sets.append(predicate("B", b))
    denominator = "universe"
    if n == "3":
        denominator = "C"
        sets.append(predicate("C", dict(U="bcd", I="a", D="b", P="bc")[f]))
    if f != "P":
        sets.append(dict(id="R", rule="rule-R", op=OPS[f], left="A",
                         right="universe" if b == "universe" else "B"))
    numerator = "A" if f == "P" else "R"
    if n == "5":
        del sets[-1]["rule"]
    return dict(profile="measurement/population/99" if n == "6" else PROFILE,
                frame="F", closure=dict(closed=True, basis="complete roster"),
                opportunities={i: dict.fromkeys(ROLES, i) for i in "abcd"},
                observations={"r" + str(i): dict(opportunity=x, repeat="t" + str(i),
                              event="e2" if x == "b" else "e1") for i, x in enumerate("aab", 1)},
                sets=sets, proportions=dict(rate=dict(numerator=numerator, denominator=denominator,
                                            estimand=numerator + "-over-" + denominator)))


def contract(f):
    return dict(operation=OPS[f], profile=PROFILE, files=FILES, output="proportions/rate",
                declaration="predicate" if f == "P" else OPS[f],
                rule="rule-A" if f == "P" else "rule-R", denominator="universe")


def calculate(raw):
    return account(raw, digest(raw))


def execute(k, case):
    if k.endswith("7"):
        return probe(contract(k[0]), case, dict(case, frame="G"), calculate)
    try:
        return calculate(encode(case))
    except (DataError, UnsupportedOperation) as error:
        return dict(error=type(error).__name__, detail=str(error))


def matches(k, case, actual):
    f, n = k
    if n in "3568":
        fields = ("included, excluded, pending" if f == "P" else "left, right")
        path = "/sets/0" if f == "P" else "/sets/2"
        reason = {"3": "/proportions/rate: numerator outside denominator",
                  "5": path + ": expected exactly id, rule, op, " + fields,
                  "6": "/profile: unfamiliar population profile",
                  "8": "/sets/0: not a partition"}[n]
        return actual == dict(error="UnsupportedOperation" if n == "6" else "DataError", detail=reason)
    if n == "7":
        if not verified(contract(f), case, dict(case, frame="G"), actual):
            return False
        actual = actual["calculation"]
    target = parts((MISSING if n == "4" else SECOND if n == "2" else FIRST)[f])
    count = len(target["included"])
    rate = dict(case["proportions"]["rate"], included_counts=[count, 4],
                pending_count=len(target["pending"]), status="insufficient")
    if n != "4":
        num, den = [(0, 1), (1, 4), (1, 2), (3, 4)][count]
        rate.update(status="conditional", value=dict(numerator=str(num), denominator=str(den)))
    sets = {"universe": parts("abcd")}
    for item in case["sets"]:
        if item["op"] == "predicate":
            sets[item["id"]] = dict(included=item["included"], pending=item["pending"])
    sets[rate["numerator"]] = target
    expected = dict(population=fingerprint(case), frame="F", closure=case["closure"], rows=3,
                    observed_opportunities=2, distinct_labels=dict.fromkeys(ROLES, 4),
                    independence="unresolved", sets=sets, proportions=dict(rate=rate))
    return encode(actual) == encode(expected)


def report():
    if sha256((ROOT / "membership-oracle.psv").read_bytes()).hexdigest() != ORACLE:
        raise ValueError("changed membership answer sheet")
    controls = {}
    expected = {f + str(i): (op, branch) for f, op in OPS.items()
                for i, branch in enumerate(BRANCHES, 1)}
    for row in rows(ROOT, "membership-oracle.psv", "id operation branch scenario expected why"):
        k = row["id"]
        if expected.pop(k, None) != (row["operation"], row["branch"]):
            raise ValueError("unexpected membership case")
        case = request(k)
        actual = execute(k, case)
        controls["membership-" + k] = dict(answer=row, request=case, actual=actual,
                                           matched=matches(k, case, actual))
    if expected:
        raise ValueError("missing membership case")
    return dict(tested=len(controls), failed=sum(not c["matched"] for c in controls.values()),
                controls=controls)
