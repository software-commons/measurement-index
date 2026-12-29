"""Independent offline check of the frozen synthetic SCES transition logs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

BASE = "d35c19aa5c8034c1eb5fc5aacde31c88dc57d32f"
SEED = "0e986336ff67285c47f6a54c34fd9d00bc2f646856b57a5a645732c23313cd43"
POINTER = "sces/publication.json"
V1 = "sces/releases/fixture-v1/"
V2 = "sces/releases/fixture-v2/"
V3 = "sces/releases/fixture-v3/"
CLAIMS = V2 + "claims.json"
REPORT = "qualification.json"
OLD = "sces/advisories/fixture-v1.json"
NEW = "sces/advisories/fixture-v2.json"
STATUS = "sces/records/disposition/source-status--1.json"
NOW = "2026-11-22T23:00:00+00:00"
CLAIM = dict(kind="claim", id="observed-property", revision=1)
TIMES = {"due": "2027-01-01T00:00:00+00:00",
         "expired-source": "2027-01-01T00:00:01+00:00",
         "expired-claim": "2027-11-22T23:00:01+00:00"}
ERRORS = {"withdraw": "withdrawn-release: fixture-v2",
          "alter": "artifact-digest: " + CLAIMS,
          "omit": "incomplete-release: fixture-v2",
          "history": "history-rewrite: " + OLD,
          "dependency": "inactive-evidence: controlling-source",
          "expired-source": "stale-evidence: controlling-source",
          "expired-claim": "stale-claim: observed-property"}
ORDER = ("seed warm withdraw withdraw-recovery alter alter-recovery omit omit-recovery history "
         "history-recovery dependency dependency-recovery due expired-source clock-recovery "
         "expired-claim claim-recovery repin repin-warm").split()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()


def pin(value):
    return sha256(encode(value)).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(directory):
    require({p.name for p in directory.glob("*.json")} == {s + ".json" for s in ORDER}, "case inventory")
    logs = {}
    for name in ORDER:
        raw = (directory / (name + ".json")).read_bytes()
        pair = json.loads(raw)
        logs[name] = sha256(raw).hexdigest()
        require(encode(pair) == raw, name + " noncanonical")
        ctx, result, files = pair["context"], pair["result"], pair["inputs"]
        if name == "seed":
            require(pin(files) == SEED and ctx["base"] == BASE, "unrecognized synthetic origin")
            require(ctx["policy"] == "14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce"
                    and ctx["validator"] == "d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f",
                    "unrecognized policy")
            seed = {k: v for k, v in files.items() if k.startswith("sces/") and not k.endswith("/")}
            records = {k: v for k, v in seed.items() if k.startswith("sces/records/")}
            initial, baseline = ctx, result
        switched = name.startswith("repin")
        current = V3 if switched else V2
        expected = dict(seed)
        if switched:
            expected[V3 + "claims.json"] = expected.pop(CLAIMS)
            del expected[V2 + REPORT]
            if name == "repin":
                successor = files[POINTER], files[V3 + REPORT]
                require(successor[0] != seed[POINTER] and successor[1] != seed[V2 + REPORT], "same edition")
            expected[POINTER], expected[V3 + REPORT] = successor
        if name == "withdraw":
            expected[NEW] = pin(dict(report=dict(path=V2 + REPORT, sha256=seed[V2 + REPORT]),
                                     affected=[CLAIM], reason="Synthetic withdrawal.", recorded=NOW[:19] + "Z"))
        elif name in ("alter", "history"):
            path = CLAIMS if name == "alter" else OLD
            require(files[path] != expected[path], name + " missing change")
            expected[path] = files[path]
        elif name == "omit":
            del expected[CLAIMS]
        elif name == "dependency":
            expected[STATUS] = pin(dict(kind="disposition", id="source-status", revision=1,
                                        target=dict(kind="source", id="controlling-source", revision=1),
                                        evidence="insufficient", verification="invalidated", finding="unknown",
                                        reason="Synthetic withdrawal.", recorded=NOW[:19] + "Z"))
        require(expected == {k: v for k, v in files.items() if k.startswith("sces/") and not k.endswith("/")},
                name + " mutation")
        require(ctx == dict(initial, selection=expected[POINTER]), name + " context")
        require(encode(pair["alternate"]) == encode(result) and pair["sha256"] == pin(result),
                name + " differential")
        require(result["time"] == TIMES.get(name, NOW), name + " clock")
        history = [[k, expected[k]] for k in sorted(seed)
                   if k.startswith(("sces/records/", "sces/artifacts/", V1)) or k == OLD]
        require(result["history"] == (history[:1] if name == "history" else history), name + " history")
        require(all(expected[k] == v for k, v in result["files"].items()), name + " reads")
        success = name not in ERRORS
        warm = not name.endswith("-recovery") and name not in ("seed", "repin")
        stages = ["registry", "history-and-publication"]
        if success:
            stages += ["eligible", "edition-screen", "coverage"]
            receipt = dict(selection=expected[POINTER], claims=[CLAIM],
                           outputs={current + k: expected[current + k] for k in ("claims.json", REPORT)})
            require(result["builds"] == [receipt, receipt] and result["previous"] is None
                    and result["releases"] == ["fixture-v1"] and result["files"] == expected
                    and result["publication"] == "qualified " + current.split("/")[2] + " (1 selected claims)"
                    and result["eligible"] == [["claim", CLAIM["id"], 1]], name + " receipts")
            if name == "repin":
                baseline = result
            require(encode(result) == encode(dict(baseline, time=result["time"])), name + " recovery")
        else:
            require(result["error"] == ["Invalid", ERRORS[name]] and "builds" not in result
                    and "publication" not in result, name + " error")
        require(result["checks"] == stages and result["ok"] is success, name + " outcome")
        actual = {k: v for k, v in expected.items() if k.startswith("sces/records/")}
        first = [["adoption", "sces/adoption.json"]] + [[k.split("/")[2], k] for k in sorted(actual)]
        middle = [["qualification", V1 + REPORT], ["qualification", current + REPORT], ["withdrawal", OLD]]
        if name == "withdraw":
            middle.append(["withdrawal", NEW])
        middle.append(["selection", POINTER])
        middle = middle[:{"history": 0, "omit": 1, "alter": 2}.get(name)]
        schema = first + middle + ([["qualification", "generated report"]] * 2 + first if success else [])
        require(result["schema"] == schema and result["inputs"] == actual, name + " schema")
        require(pair["shadow"]["batch"] == 12 and pair["exercised"] is warm, name + " batch")
        for lane in ("full", "shadow"):
            trace = pair[lane]
            hits = records if warm and lane == "shadow" else {}
            calls = [dict(registry="registry" if i <= len(first) else "eligible", ordinal=i,
                          path=k, kind=kind, sha256=actual[k], action="reuse" if k in hits else "check")
                     for i, (kind, k) in enumerate(schema, 1) if k in actual]
            require(trace["witnesses"] == hits and trace["calls"] == calls and "fallback" not in trace
                    and trace["ns"] > 0, name + " " + lane + " witness")
    return dict(logs=logs, accepted=len(ORDER) - len(ERRORS), rejected=len(ERRORS), synthetic=True)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(verify(Path(sys.argv[1]))))
