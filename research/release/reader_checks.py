"""Compare private dispatch with the byte-pinned synthetic inspection replay."""

from pathlib import Path
import sys

from commons_engine import digest, encode, parse
from measurement import reference_reader as reader
from ..extended_kit import samples
from ..obligation_review import check, read_bodies

OUTPUT = "439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f"


def exercise(candidate, baseline):
    check(digest(baseline) == OUTPUT, "changed inspection examples")
    expected = parse(baseline)["examples"]
    bodies = read_bodies(candidate.read_bytes())
    cases = parse(samples(candidate))
    check(expected.keys() == cases.keys() == {"ref/" + k for k in reader.METHODS}, "method scope")

    def claim(k, r):
        return bodies["specification"]["evidence"][f"sces/records/claim/{k}--{r}.json"].encode()

    for key, sample in cases.items():
        body = bodies[key]
        pair = sample["assessment"]
        axes = {axis["meaning"] for axis in body["design"]["rule"]["conditions"].values()}
        for role, operation in (("comparison", reader.COMPARE), ("calculation", reader.CALCULATE)):
            packet = pair if role == "comparison" else sample["packet"]
            raw = encode(packet)
            duration = role == "calculation" and key == "ref/duration"

            def support(k, r):
                if r != 1:
                    return None
                if role == "comparison":
                    return encode(k)
                if duration:
                    return encode(sample["records"][k])
                return encode(sample["record"] if k == packet["assessment"]["id"] else dict(key=k))

            def run(source=claim, resolve=support, meanings=axes):
                return reader._evaluate(body, operation, raw, digest(raw), resolve_claim=source,
                                        resolve_support=resolve, understood=meanings,
                                        system=encode(sample["system"]) if duration else None)

            check(encode(run()) == encode(expected[key][role]), "dispatch differs " + key + role)
            for result in (run(source=lambda *_: None), run(resolve=lambda *_: None)):
                check(result.get("status") == "insufficient" if role == "calculation"
                      else result["outcome"] == "insufficient-evidence", "missing support " + key)
            if role == "comparison":
                check(run(meanings=set())["outcome"] == "unsupported-interpretation", "unknown axes")


if __name__ == "__main__":
    exercise(Path(sys.argv[1]), Path(sys.argv[2]).read_bytes())
    print("Seven calculations, seven comparisons, 28 evidence gaps and seven unknown designs checked.")
