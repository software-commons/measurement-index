"""Compare the independent standard-library calculation to the pinned offline application."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

KIT = "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec"
DATA = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
READER = "51bcfcc6a5892a9d832e9c7dc95f7a1379620ed6616050b629ccb2b689e0b15e"
SECOND = "8650a0d741cfd601d164b6d81ff3d60b7c6d6e730f8b6e14a9aafeda82f78fc0"
FIRST = "439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def metadata(key, result, packet):
    from commons_engine import digest, encode
    from measurement.population import account

    if key == "ref/duration":
        return dict(unit=result["target"], endpoint=result["endpoint"])
    if key == "ref/eligible-count":
        return dict(included=result["members"]["included"])
    if key == "ref/proportion":
        raw = encode(packet["input"]["population"])
        members = account(raw, digest(raw))["sets"]
        return {k: members[result[k]]["included"] for k in ("numerator", "denominator")}
    if key == "ref/exposure-rate":
        return dict(events=result["supported_count"], exposure=result["known_exposure"])
    if key == "ref/ordered-judgment":
        position, = set(result["positions"].values())
        return dict(position=position, panel=sorted(result["ratings"]))
    require(key in ("ref/empirical-quantile", "ref/sample-mean"), "unknown sample")
    summary = dict(n=result["listed"], unit=result["unit"])
    if key == "ref/empirical-quantile":
        rank, = set(result["ranks"])
        contributor, = set(result["contributors"])
        summary.update(rank=rank, contributor=contributor)
    return summary


def compare(body, row):
    from commons_engine import digest, encode
    from measurement.design import assess

    axis = min(row["findings"])
    rule = body["design"]["rule"]
    known = {item["meaning"] for item in rule["conditions"].values()}
    records = {(r["id"], r["revision"]): encode(r["id"])
               for r in [*row["pair"].values(), row["evidence"]]}
    gap = dict(status="unavailable", reason="synthetic trial")
    verdicts = {}
    for name, finding in (("baseline", "agreed"), ("different", "different"),
                          ("unavailable", gap), ("unsupported", "agreed")):
        request = encode(dict(row, findings=row["findings"] | {axis: finding}))
        remove = {rule["conditions"][axis]["meaning"]} if name == "unsupported" else set()
        response = assess(encode(body), request, expected_body=row["body"],
                          expected_assessment=digest(request), understood=known - remove,
                          resolve=lambda k, r: records.get((k, r)))
        require(response["authority"] == "conditional", "unexpected authority")
        verdicts[name] = response["outcome"]
    return axis, verdicts


def main(app, ledger):
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        kit, data, second = (root / k for k in ("app.zip", "data.zip", "second.py"))
        for path, target, pin in ((app, kit, KIT), (ledger, data, DATA),
                                  (Path(__file__).with_name("public_reader.py"), second, READER)):
            raw = path.read_bytes()
            require(sha256(raw).hexdigest() == pin, "wrong input " + path.name)
            target.write_bytes(raw)
        cmd = [sys.executable, "-I", "-B", "-S"]
        first = subprocess.check_output(cmd + [str(kit), str(data)], cwd=root)
        independent = subprocess.check_output(cmd + [str(second), str(kit), str(data)], cwd=root)
        require(sha256(first).hexdigest() == FIRST and sha256(independent).hexdigest() == SECOND,
                "changed output")
        sys.path.append(str(kit))
        from commons_engine import encode, parse
        with ZipFile(kit) as z:
            samples = parse(z.read("example/references.json"))
        with ZipFile(data) as z:
            records = [parse(z.read(k)) for k in z.namelist() if k.startswith("measurement/records/")]
        bodies = {r["selector"]: r for r in records if r["kind"] == "reference"}
        projected = {}
        for key, case in parse(first)["examples"].items():
            result = case["calculation"]
            require(result["status"] == "conditional", "unexpected result")
            value = result.get("result", result)
            axis, verdicts = compare(bodies[key], samples[key]["assessment"])
            require(case["comparison"]["outcome"] == verdicts["baseline"], "baseline drift")
            projected[key] = dict(value=value["value"], axis=axis, comparisons=verdicts,
                                  metadata=metadata(key, value, samples[key]["packet"]))
        require(len(projected) == 7 and encode(projected) == independent, "reader disagreement")
        sys.stdout.buffer.write(encode(projected))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
