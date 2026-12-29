"""Bind retained paired evidence and all adverse controls into one local case inventory."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from research.selection_checks import predecessor, supplement, transition_oracle
import sys

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "selection_checks"
HISTORY = {"shadow": ("b5ae156", 43), "warm": ("a0dd12f", 38), "path": ("494714a", 13)}
NEGATIVE = {
    "withdrawn": ("withdrawn-release", "6ae9963fc946c772ddb048ed3f94b28643e4f9be0797d6eeb80ab3bb29ac88e3"),
    "changed": ("artifact-digest", "4c69f259b8c48628ee0a91ff670bdc635bfd92e68c0042dba7f35dfd883797c1"),
    "incomplete": ("incomplete-release", "e5ac379c2ac440372650d91142d86d1df89228b2c3b8a309f9ef654311110d95"),
}


def pin(raw):
    return sha256(raw).hexdigest()


def canonical(data):
    return (json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def summarize(group, name, outcome, pair, raw):
    item = dict(group=group, name=name, outcome=outcome, log=pin(raw))
    if group == "path" and name == "break":
        require(canonical(pair["full"]) == canonical(pair["alternate"])
                and pair["full"]["checks"][-1] == "investigation/02", "path interruption")
        return dict(item, stage="interrupted after investigation/02")
    if outcome == "divergence":
        details = pair["details"]
        require(canonical(details["full"]) != canonical(details["shadow"]), "injection not detected")
        return dict(item, stage="injected")
    if outcome in ("reader", "policy", "disabled", "interrupt", "selection"):
        return dict(item, stage="stop")
    result = pair["result"]
    trace = pair["shadow"]
    full = pair["full"]
    expected = "pass" if result["ok"] else result["error"][1].split(":")[0]
    require(outcome == expected and canonical(result) == canonical(pair["alternate"])
            and pin(canonical(result)) == pair["sha256"], "different result " + name)
    require(not full["witnesses"] and not full.get("investigations", {}).get("reused"),
            "full path reused results")
    schemas = trace["witnesses"]
    snapshots = trace.get("investigations", {}).get("reused", {})
    require(all(pair["inputs"][k] == result["inputs"][k] == v for k, v in schemas.items()),
            "changed schema input")
    return dict(item, stage=result["checks"][-1], schemas=len(schemas), snapshots=len(snapshots),
                witnesses=pin(canonical([schemas, snapshots])), semantic=pair["sha256"],
                full_ns=full["ns"], trial_ns=trace["ns"])


def historical(work, group, revision, count):
    manifest = ROOT / (group + "-trials.psv")
    cases = list(csv.DictReader(manifest.read_text().splitlines(), delimiter="|"))
    audit = json.loads((ROOT / (group + "-trials-" + revision + ".json")).read_bytes())
    require(pin(manifest.read_bytes()) == audit["manifest"] and len(cases) == count
            and {c["id"] for c in cases} == audit["cases"].keys(), group + " manifest")
    digest = sha256()
    with (work / ("trials-" + revision + ".jsonl")).open("rb") as logs:
        for case, raw in zip(cases, logs, strict=True):
            digest.update(raw)
            row = json.loads(raw)
            name = case["id"]
            expected = audit["cases"][name]
            require(row["spec"] == case and row["candidate"] == audit["candidate"]
                    and row["manifest"] == audit["manifest"] and row["criteria"]
                    and all(v is True for v in row["criteria"].values())
                    and row["outcome"] == expected["outcome"] == case["expected"], name)
            item = summarize(group, name, case["expected"], row["report"], raw)
            if "semantic" in item:
                require(all(item[k] == expected[k] for k in
                            ("semantic", "full_ns", "trial_ns", "schemas", "snapshots"))
                        and item["stage"] == expected["checks"][-1], "audit mismatch " + name)
            yield item
    require(digest.hexdigest() == audit["log"], "historical stream")

def collect(work):
    for group, (revision, count) in HISTORY.items():
        yield from historical(work, group, revision, count)
    root = work / "paired-3efb23b"
    marker = json.loads((root / "complete.json").read_bytes())
    record = json.loads((HERE / "observation.json").read_bytes())
    archive = work / "mi-selection-replay-1"
    require((archive / "complete.json").read_bytes() == (HERE / "observation.json").read_bytes()
            and len(record["outputs"]) == 13 and record["approval"] is None, "active record")
    for key, value in record["outputs"].items():
        require(pin((archive / key).read_bytes()) == value, "active output " + key)
    for name in ("cold", "warm"):
        folder = root / name
        raw = (folder / "registry.json").read_bytes()
        summary = (folder / "summary.json").read_bytes()
        data = json.loads(summary)
        require(pin(summary) == marker[name] and pin(raw) == data["log"] and data["authorization"] is None
                and data["full"]["outputs"] == data["trial"]["outputs"]
                and len(data["full"]["outputs"]) == 11, "integrated observation")
        for key, value in data["full"]["outputs"].items():
            body = (folder / "full" / key).read_bytes()
            require(body == (folder / "trial" / key).read_bytes() and pin(body) == value, "product " + key)
        yield summarize("integrated", name, "pass", json.loads(raw), raw)
        raw = (work / "mi-selection-parity-1" / (name + ".json")).read_bytes()
        require(pin(raw) == record["logs"][name]["raw"], "active log")
        yield summarize("selected", name, "pass", json.loads(raw), raw)
    for name, (expected, key) in NEGATIVE.items():
        raw = (work / "mi-selection-negative-2" / (name + ".json")).read_bytes()
        require(pin(raw) == key, "negative log")
        yield summarize("adverse", name, expected, json.loads(raw), raw)
    observed = json.loads((HERE / "transition-results.json").read_bytes())
    require(transition_oracle.verify(work / "mi-transition-2") == observed, "transition log")
    for name in transition_oracle.ORDER:
        raw = (work / "mi-transition-2" / (name + ".json")).read_bytes()
        expected = transition_oracle.ERRORS.get(name, "pass").split(":")[0]
        yield summarize("transition", name, expected, json.loads(raw), raw)
    for name, expected, hits in predecessor.STEPS:
        raw = (work / "mi-predecessor-1" / (name + ".json")).read_bytes()
        entry = summarize("predecessor", name, expected, json.loads(raw), raw)
        require(entry["schemas"] == hits, "predecessor witnesses")
        yield entry
    for name, _, outcome, _ in supplement.STEPS:
        raw = (work / "mi-parity-supp-1" / (name + ".json")).read_bytes()
        yield summarize("supplement", name, outcome, json.loads(raw), raw)


def matrix(work):
    cases = list(collect(work))
    expected = dict(shadow=43, warm=38, path=13, integrated=2, selected=2, adverse=3, transition=19,
                    predecessor=7, supplement=7)
    require(Counter(c["group"] for c in cases) == expected
            and len({(c["group"], c["name"]) for c in cases}) == len(cases), "combined inventory")
    paths = ["shadow.py", "shadow_graph.py", "history_batch.py", "shadow_trials.py", "warm_trials.py",
             "path_trials.py", "trial_audit.py", "integrated_shadow.py", "equivalence-observation.py",
             "selection_parity.py", "selection_checks/observation.json", "selection_checks/transition-results.json"]
    paths += ["selection_checks/" + p.name for p in sorted(HERE.glob("*.py"))]
    sources = {name: pin((ROOT / name).read_bytes()) for name in paths}
    historical_inputs = {}
    for group, (revision, count) in HISTORY.items():
        name = group + "-trials-" + revision + ".json"
        raw = (ROOT / name).read_bytes()
        data = json.loads(raw)
        historical_inputs[name] = dict(candidate=data["candidate"], manifest=data["manifest"],
                                       log=data["log"], audit=pin(raw))
    return dict(scope="development observations", authorization=None, historical=historical_inputs,
                drivers=sources, cases=cases)


if __name__ == "__main__":
    print(json.dumps(matrix(Path(sys.argv[1])), sort_keys=True, indent=2))
