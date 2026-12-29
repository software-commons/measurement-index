"""Replay the six finite references against reviewed bodies and the earlier cases."""

from pathlib import Path
import sys

from commons_engine import DataError, encode, parse
from measurement import finite
from measurement.exact import parse_rational
from .obligation_review import check, pin, read_bodies
from .reader_replay import ROWS, verified
from .reference_inputs import examples
from .reference_replay import FAMILIES


def fixture(key, source):
    ref = FAMILIES[key[0]]
    if key[0] in "cp":
        data = dict(population=source, select="included" if key[0] == "c" else "share")
    elif key[0] == "j":
        data = dict(row=source["request"]["left"], use=source["request"]["use"], manual=source["manual"])
    else:
        data = source
    assessment = dict(synthetic=key, definition=finite.DEFINITIONS[ref], input=pin(data))
    return dict(profile=finite.PROFILE, reference=ref, definition=finite.DEFINITIONS[ref], input=data,
                checks=dict.fromkeys(finite.CHECKS[ref], "verified"),
                assessment=dict(id="synthetic/" + key, revision=1, sha256=pin(assessment))), encode(assessment)


def observe(key, answer):
    result = answer["result"]
    if answer["status"] != "conditional":
        check("value" not in result, "unexpected value")
        return answer["status"]
    if key[0] == "j":
        return result["value"]
    value = str(parse_rational(result["value"]))
    if key[0] == "q":
        rank, other = result["ranks"]
        member, second = result["contributors"]
        check(rank == other and member == second and not parse_rational(result["upper_weight"]),
              "interpolated rank")
        value += f" rank {rank} id {member}"
    return value


def verify(archive, ledger):
    bodies = read_bodies(archive.read_bytes())
    rows = parse(verified(ledger, ROWS))["rows"]
    evidence = bodies["specification"]["evidence"]
    cases = {}

    def lookup(name, revision):
        return evidence[f"sces/records/claim/{name}--{revision}.json"].encode()

    for key, item in examples():
        if key[0] == "d":
            continue
        request, record = fixture(key, item)
        slot = "ref/" + request["reference"]
        row = rows[slot]
        prior = row["cases"][key]
        check(key not in cases and pin(bodies[slot]) == row["body"] and pin(item) == prior["request"]
              and prior["match"], "changed trial " + key)

        def support(label, revision):
            check(revision == 1, "different synthetic support")
            return record if label == request["assessment"]["id"] else encode(dict(key=label))

        try:
            result = finite.evaluate(bodies[slot]["definition"].encode(), encode(request), pin(request),
                                     resolve_claim=lookup, resolve_support=support)
        except DataError as error:
            message = str(error)
            expected = prior["diagnostic"]
            if key == "j5":
                check(expected == "/left: undeclared category", key)
                expected = "/input/row: undeclared category"
            check(expected == message and prior["observed"] == "invalid", key)
            result = dict(rejection=message)
        else:
            check(observe(key, result) == prior["observed"] and prior["diagnostic"] is None
                  and result["authority"] == "conditional" and result["request"] == pin(request), key)
        cases[key] = dict(original=item, historical=prior, request=request, result=result, scope=row["scope"])
    check(len(cases) == 32 and set(cases) == {k for ref in finite.DEFINITIONS
                                            for k in rows["ref/" + ref]["cases"]}, "different cases")
    return dict(synthetic=True, cases=cases, approval=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(verify(*map(Path, sys.argv[1:]))))
