"""Replay duration revision 3 with invented offline host records. No grants."""

from pathlib import Path
import sys

from commons_engine import encode, parse
from measurement import elapsed
from measurement.exact import parse_rational
from .obligation_review import read_bodies, pin, check
from .reader_replay import ROWS, verified
from .reference_inputs import examples
from .elapsed_challenges import ORACLE, exercise, system


def fixture(key, item):
    endpoint = "end" if item["end"] is not None else "right-censor"
    stop = item["end"] if endpoint == "end" else item["censor"]
    checks = dict.fromkeys(elapsed.CHECKS, "verified")
    if endpoint == "right-censor":
        checks["continued-risk"] = "verified"
    if item["aligned"] is not True:
        checks["alignment"] = "violation" if item["aligned"] is False else "unresolved"
    support = dict(observation=dict(id=key, start=item["start"], stop=stop, endpoint=endpoint),
                   protocol=dict(pair=item["pair"], suspend=item["suspend"]),
                   clock=dict(system=pin(item["system"]), unit="ms"), assessment=checks)
    records, refs = {}, {}
    for role, contents in support.items():
        label = "trial/" + key + "/" + role
        refs[role] = dict(id=label, revision=1, sha256=pin(contents))
        records[label, 1] = encode(contents)
    data = dict(profile=elapsed.PROFILE, definition=elapsed.REFERENCE, target=item["target"],
                time=dict(kind="time", axis="t", basis="clock"), system=pin(item["system"]),
                checks=checks, endpoint=endpoint, support=refs,
                start=dict(unit="ms", value=item["start"]), stop=dict(unit="ms", value=stop))
    return data, records


def verify(archive, ledger):
    bodies = read_bodies(archive.read_bytes())
    rows = parse(verified(ledger, ROWS))["rows"]
    body = bodies["ref/duration"]
    row = rows["ref/duration"]
    check(pin(body) == row["body"] and body["sha256"] == elapsed.REFERENCE, "duration body")
    evidence = bodies["specification"]["evidence"]
    raw = body["definition"].encode()

    def lookup(name, revision):
        return evidence[f"sces/records/claim/{name}--{revision}.json"].encode()

    cases = {}
    for key, item in examples():
        if key not in row["cases"]:
            continue
        prior = row["cases"][key]
        check(key not in cases and prior["request"] == pin(item), "different duration trial")
        data, records = fixture(key, item)
        result = elapsed.elapsed(raw, encode(data), pin(data), encode(item["system"]),
                                 resolve_claim=lookup, resolve_support=lambda k, r: records.get((k, r)))
        status = result["status"]
        if status == "conditional":
            outcome = str(parse_rational(result["value"]))
        elif "lower_bound" in result:
            check(status == "insufficient" and "value" not in result, "exact censor")
            outcome = "censored >= " + str(parse_rational(result["lower_bound"]))
        else:
            check("value" not in result, "unexpected duration")
            outcome = status
        check(outcome == prior["observed"] and prior["match"] == (key != "d6"), key)
        cases[key] = dict(original=item, historical=prior, request=data, result=result)
    check(len(cases) == len(row["cases"]) == 6, "missing duration trial")
    verified(Path(__file__).with_name("elapsed-oracle.md"), ORACLE)
    return dict(scope=row["scope"], synthetic=True, cases=cases, approval=None,
                oracle=ORACLE, challenges=exercise(raw, lookup), coordinates=system())


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(verify(*map(Path, sys.argv[1:]))))
