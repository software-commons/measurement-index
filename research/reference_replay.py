"""Exercise the declared collection on pinned synthetic requests only."""

from pathlib import Path
import sys

from commons_engine import DataError, VERSION, digest, encode
from measurement import exposure, judgment, population, sample, units
from measurement.exact import Arithmetic, parse_rational, render
from .ledger import ROOT, rows
from .limits_example import pin
from .reference_inputs import examples, fingerprints
from .reference_inventory import inventory, assess, check_premises

ANSWERS = "ee634089aec3308e62a4153b7649eca812dfc2e9dc64428068e7b212ccf34f25"
FAMILIES = dict(d="duration", c="eligible-count", p="proportion", e="exposure-rate",
                m="sample-mean", q="empirical-quantile", j="ordered-judgment")
INPUTS = "ff9b27696f2b5862d86a7af4a9a50dfdb8412b2e3511b6d8aecaf3a2141b9cca"
COLLECTION = "743817ced1c17341d89dc2d78dc555cba819e0035350b06cebd31d0d8826f5ca"
ERRORS = {"d3": "reversed pair", "d6": "unaligned clocks", "c5": "/sets/0/included: unknown member",
          "p4": "/proportions/share: numerator outside denominator",
          "e3": "/events/0: event outside subject support", "m5": "/eligible: duplicate opportunity",
          "q7": "/probability: outside unit interval", "j5": "/left: undeclared category"}


def duration(doc):
    if doc["aligned"] is None:
        return dict(status="insufficient", reason="alignment unknown")
    if doc["aligned"] is not True:
        raise DataError("unaligned clocks")
    system = units.UnitSystem(encode(doc["system"]))
    results = {}
    endpoint = "end" if doc["end"] is not None else "censor"
    for key in ("start", endpoint):
        results[key] = system.convert(doc[key], "ms", doc["target"], "level")
        if results[key]["status"] != "known":
            return dict(status="insufficient", conversions=results)
    span = Arithmetic().apply("subtract", parse_rational(results[endpoint]["value"]),
                              parse_rational(results["start"]["value"]))
    if span < 0:
        raise DataError("reversed pair")
    if endpoint == "censor":
        return dict(status="insufficient", conversions=results, lower_bound=render(span))
    return dict(status="conditional", conversions=results, value=render(span))


def execute(group, data):
    if group == "d":
        return duration(data)
    if group in ("c", "p"):
        frame = population.account(encode(data), fingerprints(data))
        if group == "p":
            return dict(frame=frame, **frame["proportions"]["share"])
        members = frame["sets"]["included"]
        count = dict(profile=sample.PROFILE, op="count", frame=pin("frame"), method=pin("count"),
                     closed=frame["closure"]["closed"] and not members["pending"],
                     eligible=members["included"])
        return dict(population=frame, count_request=count,
                    **sample.summarize(encode(count), fingerprints(count)))
    if group == "e":
        return exposure.rate(encode(data), fingerprints(data))
    request = data["request"]
    if group in ("m", "q"):
        return sample.summarize(encode(request), fingerprints(request), encode(data["system"]))
    if group != "j":
        raise ValueError("unexpected group")
    manual = encode(data["manual"])
    report = judgment.compare(encode(request), fingerprints(request), manual, manual)
    result = report["left"]
    if result["conflict"]:
        return dict(status="conflict", comparison=report)
    if result["gaps"]:
        return dict(status="insufficient", comparison=report)
    return dict(status="conditional", value=result["category"], comparison=report)


def match(key, answer, actual):
    status = actual["status"]
    if status == "invalid":
        return (answer["status"] == status and answer["value"] == "-" and "value" not in actual
                and key in ERRORS and actual["diagnostic"] == ERRORS[key])
    if status != "conditional":
        return status == answer["status"] and answer["value"] == "-" and "value" not in actual
    value = actual["value"]
    if key[0] != "j":
        n = parse_rational(value)
        value = f"{n.numerator}/{n.denominator}"
    return answer["status"] == "known" and answer["value"] == value


def replay():
    sheet = "reference-predictions.psv"
    if digest((ROOT / sheet).read_bytes()) != ANSWERS:
        raise ValueError("changed reference expectations")
    inputs = list(examples())
    expected = list(rows(ROOT, sheet, "id status value reason"))
    keys = [key for key, data in inputs]
    if len(set(keys)) != 38 or keys != [row["id"] for row in expected]:
        raise ValueError("unmatched reference inventory")
    candidates = inventory()
    if fingerprints(candidates) != COLLECTION or fingerprints(dict(inputs)) != INPUTS:
        raise ValueError("changed candidate or fixture")
    cases = {}
    for (key, doc), answer in zip(inputs, expected, strict=True):
        name = FAMILIES[key[0]]
        try:
            result = execute(key[0], doc)
        except DataError as error:
            result = dict(status="invalid", diagnostic=str(error))
        cases[key] = dict(reference=name, definition=candidates[name]["sha256"],
                          request=doc, request_digest=fingerprints(doc), prediction=answer,
                          result=result, matched=match(key, answer, result))
    return dict(scope="synthetic-only", engine=VERSION, answers=ANSWERS, candidates=candidates,
                cases=cases, failed=[k for k, row in cases.items() if not row["matched"]],
                selection=None, qualification=None)


def report(policy):
    result = replay()
    result["checked"] = check_premises(result["candidates"], *assess(ROOT.parent, policy))
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply a pinned SCES checkout")
    output = report(Path(sys.argv[1]))
    sys.stdout.buffer.write(encode(output))
    raise SystemExit(int(bool(output["failed"])))
