"""Run only the synthetic examples embedded in the separately trusted application."""

from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from measurement import design, elapsed, finite
from inspection import inspect, require


def exercise(kit, candidate):
    inspection = inspect(kit, candidate)
    raw = candidate.read_bytes()
    require(digest(raw) == inspection["candidate"], "changed example foundation")
    with ZipFile(BytesIO(raw)) as data:
        bodies = {}
        for name in data.namelist():
            if name.startswith("measurement/records/"):
                body = parse(data.read(name))
                bodies[body["selector"]] = body
    with ZipFile(kit) as app:
        samples = parse(app.read("example/references.json"))
    require(sorted(samples) == inspection["references"], "incomplete examples")

    def claim(name, revision):
        path = f"sces/records/claim/{name}--{revision}.json"
        return bodies["specification"]["evidence"][path].encode()

    answers = {}
    for key, sample in samples.items():
        body = bodies[key]
        definition = body["definition"].encode()
        assessment = sample["assessment"]
        scope = "strict-design/" + key[4:] + "/" + body["sha256"]
        ids = {r["id"] for r in [*assessment["pair"].values(), assessment["evidence"]]}
        comparison = design.assess(
            encode(body), encode(assessment), expected_body=assessment["body"],
            expected_assessment=digest(encode(assessment)),
            understood={scope + "/" + axis for axis in assessment["findings"]},
            resolve=lambda k, r: encode(k) if r == 1 and k in ids else None)
        packet = encode(sample["packet"])
        if key == "ref/duration":
            result = elapsed.elapsed(
                definition, packet, digest(packet), encode(sample["system"]), resolve_claim=claim,
                resolve_support=lambda k, r: encode(sample["records"][k])
                if r == 1 and k in sample["records"] else None)
        else:
            def support(label, revision):
                if revision != 1:
                    return None
                return encode(sample["record"] if label == sample["packet"]["assessment"]["id"]
                              else dict(key=label))

            result = finite.evaluate(definition, packet, digest(packet),
                                     resolve_claim=claim, resolve_support=support)
        require(comparison["authority"] == "conditional" and result["status"] == "conditional",
                "unexpected example outcome")
        answers[key] = dict(comparison=comparison, calculation=result)
    return dict(inspection=inspection, examples=answers, synthetic=True, approval=None)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply the third inspection ZIP")
    sys.stdout.buffer.write(encode(exercise(Path(sys.argv[0]), Path(sys.argv[1]))))
