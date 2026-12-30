"""Synthetic publication handoff. No claim of admission or real consumer adoption."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


COUNT = "2422bcb38cf84857936652f06b90e7dd"
DEFINITION = "3c8eb5f151075e7a6c21dea6baff1243ac4e88eb1cb39d22ba95a8e6f62c2b75"
OWNER = "software-commons/measurement-index"
NAMESPACES = ("operation", "reference", "specification", "theory")
# Fixture host support only. Never infer support from a package's requirements.
FEATURES = ("45b557ae40712bc480966a6a4f34505295bc471a5ecfc9b51b44b221295ad328",
            "c41096a4fd5202b33fc6b467129638e94c77f111e9315631ec434a8df6980d16",
            "005fe2217125aea49da4642f2b9c5f06bfc3e61298ef726bf021bf9cbedffa16")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def examples(lock):
    # Each owner keeps a private copy of the exact reference, not a live link.
    return {
        "language": dict(reference=lock.copy(), syntax="emit item", event="emission"),
        "capability": dict(reference=lock.copy(), condition="eligible emissions in observed frame"),
        "context": dict(reference=lock.copy(), population="batch-1", eligible=["a", "c", "d"]),
        "workload": dict(reference=lock.copy(), batch="batch-1", planned=["a", "b", "c", "d"]),
        "observation": dict(reference=lock.copy(), batch="batch-1", event="emission",
                            frame=["a", "b", "c"], eligible_reports=["c", "a", "a"],
                            frame_complete=True),
        "atlas": dict(reference=lock.copy(), frame_minimum=3),
    }


def join(records, lock):
    from commons_engine import encode
    for data in records.values():
        require(encode(data["reference"]) == encode(lock), "different reference")
    context, plan = records["context"], records["workload"]
    obs, language = records["observation"], records["language"]
    require(obs["event"] == language["event"] == "emission"
            and language["syntax"] == "emit item"
            and records["capability"]["condition"] == "eligible emissions in observed frame",
            "different event")
    require(context["population"] == plan["batch"] == obs["batch"], "different population")
    frame, planned = set(obs["frame"]), set(plan["planned"])
    require(set(context["eligible"]) <= planned, "unknown population member")
    require(frame <= planned and set(obs["eligible_reports"]) <= frame, "unresolved event")
    if obs["frame_complete"] is not True:
        return dict(status="insufficient-evidence")
    # One stable ID per event. Reports can repeat. Completeness covers only the observed frame.
    # Local arithmetic on stipulated, resolved IDs. Count each once.
    qualifying = frame.intersection(context["eligible"])
    require(qualifying == set(obs["eligible_reports"]), "unreconciled eligible set")
    value = len(qualifying)
    return dict(status="illustration", realized=value, omitted=sorted(planned - frame),
                meets_frame_minimum=value >= records["atlas"]["frame_minimum"])


def exercise(path, document, edition, revision):
    from commons_engine import digest, encode, parse
    from measurement.product import Input, inspect
    source = Input(path, document, OWNER, NAMESPACES)
    unknown = inspect([source], COUNT, "inspect", semantics=FEATURES[:-1])
    require(unknown["capability"] == "unsupported-interpretation", "unknown schema accepted")
    view = inspect([source], COUNT, "inspect", semantics=FEATURES)
    require(view["capability"] == "features-present" and view["admission"] == "inspection-only",
            "unexpected capability or authority")
    package, = view["packages"]
    identity = package["identity"]
    require(package["owner"] == OWNER and identity["edition"] == edition
            and identity["dataset"] == "measurement-index" and identity["sha256"] == document,
            "wrong package")
    item, = (row for row in view["dependencies"] if row["id"] == COUNT)
    target = item["record"]
    body = target["body"]
    require(item["owner"] == OWNER and target["entry"]["revision"] == revision
            and target["entry"]["namespace"] == target["entry"]["kind"] == "reference"
            and body["selector"] == "ref/eligible-count"
            and digest(body["definition"].encode()) == body["sha256"] == DEFINITION, "wrong definition")
    lock = dict(owner=OWNER, dataset=identity["dataset"], edition=edition, document=document,
                namespace="reference", kind="reference", record=COUNT, revision=revision,
                definition=DEFINITION)
    records = examples(lock)
    saved = encode(records)
    result = join(records, lock)
    require(result == dict(status="illustration", realized=2, omitted=["d"], meets_frame_minimum=False),
            "unexpected example")
    records["atlas"]["frame_minimum"] = 2
    require(join(records, lock) == dict(result, meets_frame_minimum=True), "preference changed count")
    records["observation"]["frame_complete"] = False
    require(join(records, lock) == dict(status="insufficient-evidence"), "inferred from incomplete data")
    for path, field, value, reason in (
        ("context", "eligible", ["z"], "unknown population member"),
        ("observation", "eligible_reports", ["a"], "unreconciled eligible set"),
        ("observation", "batch", "other", "different population"),
        ("workload", "planned", ["a", "b", "d"], "unknown population member"),
        ("language", "event", "read", "different event"),
    ):
        trial = parse(saved)
        trial[path][field] = value
        try:
            join(trial, lock)
        except ValueError as exc:
            require(str(exc) == reason, "wrong restriction")
        else:
            raise ValueError("missing restriction")
    for role in records:
        for field, value in (("edition", "latest"), ("document", "0" * 64), ("revision", revision + 1),
                             ("kind", "operation"), ("namespace", "other")):
            trial = parse(saved)
            trial[role]["reference"][field] = value
            try:
                join(trial, lock)
            except ValueError as exc:
                require(str(exc) == "different reference", "unrelated refusal")
            else:
                raise ValueError("accepted moving or mismatched target")
    require(join(parse(saved), lock) == result, "round trip drift")
    return encode(dict(records=parse(saved), result=result, authority=None, admission=view["admission"]))


def run(folder, library, archive, document, edition, revision):
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for name, pin in (("library.zip", library), ("foundation.zip", archive)):
            data = (folder / name).read_bytes()
            require(sha256(data).hexdigest() == pin, "different " + name)
            (root / name).write_bytes(data)
        sys.path.insert(0, str(root / "library.zip"))
        return exercise(root / "foundation.zip", document, edition, int(revision))


def compare(first, second, replay):
    require(first == replay, "old interpretation changed")
    prior, current = json.loads(first), json.loads(second)
    locks = []
    for report in (prior, current):
        require(report["authority"] is None and report["admission"] == "inspection-only",
                "unexpected authority")
        records = report["records"]
        lock = records["atlas"]["reference"]
        require(records == examples(lock), "changed example")
        locks.append(lock)
    old, new = locks
    require(old["revision"] == 4 and new["revision"] == 5 and old["document"] != new["document"]
            and old["edition"] != new["edition"] and old["definition"] == new["definition"] == DEFINITION,
            "wrong edition transition")
    require(prior["result"] == current["result"], "different illustration")
    return dict(previous=sha256(first).hexdigest(), current=sha256(second).hexdigest(),
                historical=sha256(replay).hexdigest(), approval=None)


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        report = compare(*(Path(p).read_bytes() for p in sys.argv[2:]))
        print(json.dumps(report, sort_keys=True))
    else:
        sys.stdout.buffer.write(run(Path(sys.argv[1]), *sys.argv[2:]))
