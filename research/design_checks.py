"""Exercise the current design bindings using invented host findings, offline."""

from collections import Counter
from pathlib import Path
import sys

from commons_engine import DataError, encode, parse
from measurement.design import PROFILE, assess
from .obligation_review import read_bodies, pin, check
from .reader_replay import ROWS, verified
from .reference_conditions import DESIGNS

PASS = "valid-comparison"
FAIL = "invalid-comparison"
GAP = "insufficient-evidence"
UNKNOWN = "unsupported-interpretation"


def fixture(body):
    def ref(key):
        label = "synthetic/" + key
        return dict(id=label, revision=1, sha256=pin(label))

    return dict(profile=PROFILE, body=pin(body), design=body["design"]["sha256"],
                pair=dict(left=ref("first"), right=ref("second")), evidence=ref("host-review"),
                admission=dict(left="established", right="established", alignment="established"),
                findings=dict.fromkeys(DESIGNS[body["selector"][4:]].split(), "agreed"))


def exercise(body):
    sample = fixture(body)
    axes = sorted(sample["findings"])
    first, second = axes[:2]
    scope = "strict-design/" + body["selector"][4:] + "/" + body["sha256"]
    meanings = {key: scope + "/" + key for key in axes}
    results = {}

    def trial(label, expected, *, findings=None, unknown=None, admission=None, replace=None, absent=None):
        row = dict(sample, findings=sample["findings"] | (findings or {}),
                   admission=sample["admission"] | (admission or {})) | (replace or {})
        understood = set(meanings.values()) - ({meanings[unknown]} if unknown else set())
        check(label not in results, "duplicate case")
        sources = {**sample["pair"], "evidence": sample["evidence"]}
        records = {(ref["id"], 1): encode(ref["id"]) for key, ref in sources.items() if key != absent}
        try:
            report = assess(encode(body), encode(row), expected_body=sample["body"],
                            expected_assessment=pin(row), understood=understood,
                            resolve=lambda key, rev: records.get((key, rev)))
        except DataError as error:
            check(expected == "reject" and str(error).startswith("/body:"), label)
            report = dict(rejection=str(error))
        else:
            check(report["outcome"] == expected and report["authority"] == "conditional", label)
            check(report["missing"] == ([absent] if absent else []), label)
            check(report["assessment"] == pin(row) and report["definition"] == body["sha256"]
                  and all(report[k] == row[k] for k in ("body", "pair", "admission", "evidence")), label)
            reason = report["design"]
            matches, exclusions, gaps = [], [], []
            for axis in axes:
                value = row["findings"][axis]
                if isinstance(value, dict):
                    gaps.extend(dict(value, condition=axis, side=side) for side in ("left", "right"))
                elif axis != unknown:
                    (matches if value == "agreed" else exclusions).append(axis)
            unsupported = [] if not unknown else [
                dict(condition=unknown, meaning=meanings[unknown], relation="same-label")]
            check(reason["matches"] == matches and reason["exclusions"] == exclusions
                  and reason["differences"] == exclusions and reason["unsupported"] == unsupported
                  and reason["gaps"] == gaps and reason["use"] == scope
                  and reason["rule"] == sample["design"] and "outcome" not in reason, label)
        results[label] = dict(input=row, absent=absent, understood=sorted(understood),
                              expected=expected, result=report)

    trial("agree", PASS)
    trial("prior", "reject", replace=dict(design=body["prior"]["design"]))
    conflict = dict(status="conflicting", reason="incompatible accounts")
    for axis in axes:
        trial(axis + "/different", FAIL, findings={axis: "different"})
        trial(axis + "/unknown", GAP, findings={axis: dict(status="unknown", reason="no finding")})
        trial(axis + "/conflicting", GAP, findings={axis: conflict})
        trial(axis + "/unsupported", UNKNOWN, unknown=axis)
    mixed = {first: "different", second: conflict}
    trial("mixed", FAIL, findings=mixed)
    trial("mixed-unsupported", UNKNOWN, findings=mixed, unknown=second)
    trial("both-invalid", FAIL, admission=dict(left="violation", right="violation"))
    for role in ("left", "right", "evidence"):
        trial(role + "/absent", GAP, absent=role)
    trial("unverified-difference", GAP, findings=mixed, absent="evidence")
    for key in ("left", "right", "alignment"):
        for state, expected in (("violation", FAIL), ("unresolved", GAP), ("unsupported", UNKNOWN)):
            trial(key + "/admission/" + state, expected, admission={key: state})
    return results


def verify(archive, ledger):
    bodies = read_bodies(archive.read_bytes())
    rows = parse(verified(ledger, ROWS))["rows"]
    reports = {}
    for name in sorted(DESIGNS):
        key = "ref/" + name
        body = bodies[key]
        check(pin(body) == rows[key]["body"], "unreviewed reference")
        reports[key] = dict(scope=rows[key]["scope"], cases=exercise(body))
    counts = Counter(c["expected"] for row in reports.values() for c in row["cases"].values())
    return dict(synthetic=True, ledger=ROWS, counts=dict(counts), references=reports, approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(verify(*map(Path, sys.argv[1:]))))
