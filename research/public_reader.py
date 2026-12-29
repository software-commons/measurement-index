"""Independent, inspection-only reader for two fixed synthetic archives."""
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from math import ceil
from pathlib import Path
import sys
from zipfile import ZipFile


def require(ok):
    if not ok:
        raise ValueError("outside fixed rehearsal scope")


def archive(path, pin):
    data = Path(path).read_bytes()
    require(sha256(data).hexdigest() == pin)
    return ZipFile(BytesIO(data))


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":")) + "\n").encode()


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def number(obj):
    return Fraction(int(obj["numerator"]), int(obj["denominator"]))


def rational(x):
    return dict(numerator=str(x.numerator), denominator=str(x.denominator))


def population(data, count):
    p = data["population"]
    require(p["closure"]["closed"])
    universe = set(p["opportunities"])
    members = {"universe": universe}
    for row in p["sets"]:
        if row["op"] == "predicate":
            group, excluded = set(row["included"]), set(row["excluded"])
            require(not row["pending"] and not group & excluded and
                    group | excluded == universe)
        else:
            require(row["op"] == "intersection")
            group = members[row["left"]] & members[row["right"]]
        members[row["id"]] = group
    selected = data["select"]
    if count:
        ids = sorted(members[selected])
        return rational(len(ids)), dict(included=ids)
    share = p["proportions"][selected]
    top, base = (members[share[key]] for key in ("numerator", "denominator"))
    require(top <= base and base)
    return rational(Fraction(len(top), len(base))), dict(
        numerator=sorted(top), denominator=sorted(base))


def sample(data, mean):
    q = data["request"]
    require(q["system"] == digest(data["system"]) and
            q["unit"] in data["system"]["units"] and q["closed"] and
            q["grain"] == "individual" and q["scale"] == "ratio")
    values = sorted((number(x), key) for key, x in q["values"].items())
    n = len(values)
    require(n and n == len(q["eligible"]) and set(q["eligible"]) == q["values"].keys())
    meta = dict(n=n, unit=q["unit"])
    if mean:
        require(q["op"] == "mean")
        return rational(sum(x for x, key in values) / n), meta
    require(q["op"] == "quantile" and q["estimator"] == "inverse-empirical")
    rank = max(1, ceil(n * number(q["probability"])))
    result, contributor = values[rank - 1]
    return rational(result), dict(meta, rank=rank, contributor=contributor)


def rate(data):
    require(data["capture_gap"] is None and data["frame_gap"] is None)
    left, right = (number(data["window"][k]) for k in ("start", "end"))
    supports = {}
    for subject, row in data["subjects"].items():
        require(row["gap"] is None)
        merged = supports[subject] = []
        for a, b in sorted((number(t["start"]), number(t["end"]))
                           for t in row["intervals"]):
            require(left <= a < b <= right)
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
            else:
                merged.append((a, b))
    total = sum(b - a for spans in supports.values() for a, b in spans)
    require(total > 0 and total == number(data["exposure"]))
    seen = {}
    for event in data["events"]:
        subject, time = event["subject"], number(event["time"])
        require(any(a <= time < b for a, b in supports[subject]))
        require(seen.setdefault(event["id"], (subject, time)) == (subject, time))
    return rational(len(seen) / total), dict(events=len(seen), exposure=rational(total))


def evaluate(key, fixture):
    p = fixture["packet"]
    require(set(p["checks"].values()) == {"verified"})
    if key == "duration":
        records = {}
        for role, pin in p["support"].items():
            records[role] = fixture["records"][pin["id"]]
            require(digest(records[role]) == pin["sha256"])
        unit = p["target"]
        require(records["assessment"] == p["checks"] and
                records["clock"]["system"] == p["system"] == digest(fixture["system"]) and
                records["clock"]["unit"] == unit and
                records["observation"]["endpoint"] == p["endpoint"] == "end")
        for k in ("start", "stop"):
            require(p[k]["unit"] == unit and p[k]["value"] == records["observation"][k])
        delta = number(p["stop"]["value"]) - number(p["start"]["value"])
        require(delta >= 0)
        return rational(delta), dict(unit=unit, endpoint=p["endpoint"])
    d, record = p["input"], fixture["record"]
    require(digest(record) == p["assessment"]["sha256"] and
            record["definition"] == p["definition"] and digest(d) == record["input"])
    if key in ("eligible-count", "proportion"):
        return population(d, key == "eligible-count")
    if key in ("sample-mean", "empirical-quantile"):
        return sample(d, key == "sample-mean")
    if key == "exposure-rate":
        return rate(d)
    require(key == "ordered-judgment")
    row, manual = d["row"], d["manual"]
    require(row["rubric"] == digest(manual) and manual["use"] == d["use"] and
            manual["resolution"] == "unanimous" and manual["scale"] == "ordinal")
    require(all(row[k] == manual[k] for k in ("administration", "population")))
    require(row["ratings"].keys() == row["panel"].keys())
    category, = set(row["ratings"].values())
    return category, dict(position=manual["categories"].index(category),
                          panel=sorted(row["panel"]))


def compare(body, assessment):
    rule = body["design"]["rule"]
    require(digest(rule) == assessment["design"] == body["design"]["sha256"])
    require(rule["operation"] == "match-design" and
            rule["use"] == "strict-design/" + body["selector"][4:] + "/" + body["sha256"])
    axes = rule["conditions"]
    for axis, condition in axes.items():
        require(condition == dict(meaning=rule["use"] + "/" + axis,
                                  relation="same-label", requires=[]))
    for pin in [*assessment["pair"].values(), assessment["evidence"]]:
        require(pin["revision"] == 1 and digest(pin["id"]) == pin["sha256"])
    findings = assessment["findings"]
    require(axes.keys() == findings.keys())
    admissions = set(assessment["admission"].values())

    def verdict(trial, understood):
        if axes.keys() - understood or "unsupported" in admissions:
            return "unsupported-interpretation"
        if "violation" in admissions or "different" in trial.values():
            return "invalid-comparison"
        if admissions != {"established"} or any(v != "agreed" for v in trial.values()):
            return "insufficient-evidence"
        return "valid-comparison"

    axis = min(axes)
    known = set(axes)
    gap = dict(status="unavailable", reason="synthetic trial")
    return axis, dict(baseline=verdict(findings, known),
                      different=verdict(findings | {axis: "different"}, known),
                      unavailable=verdict(findings | {axis: gap}, known),
                      unsupported=verdict(findings, known - {axis}))


def main(application, ledger):
    with archive(application, "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec") as app:
        fixtures = json.loads(app.read("example/references.json"))
    results = {}
    with archive(ledger, "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b") as source:
        for name in source.namelist():
            if not name.startswith("measurement/records/"):
                continue
            body = json.loads(source.read(name))
            if body["kind"] != "reference":
                continue
            ref = body["selector"]
            f = fixtures[ref]
            definition = json.loads(body["definition"])
            require(ref not in results and ref == "ref/" + definition["id"] and
                    body["state"] == "pre-seal" and digest(body) == f["assessment"]["body"] and
                    digest(definition) == body["sha256"] == f["packet"]["definition"])
            value, metadata = evaluate(definition["id"], f)
            axis, comparisons = compare(body, f["assessment"])
            results[ref] = dict(value=value, metadata=metadata, axis=axis, comparisons=comparisons)
    require(len(results) == 7 and results.keys() == fixtures.keys())
    sys.stdout.buffer.write(encode(results))


if __name__ == "__main__":
    main(*sys.argv[1:])
