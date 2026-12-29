"""Synthetic registry transitions only. Invoke as a standalone test process."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research import shadow
from research.check_eligibility import load_policy

FIXTURE = "95e0b12abfc9e50e5b4c0040eb2a2581e9cd4766bfda5921fae78764d87d2ee1"
POINTER = "sces/publication.json"
OLD = "sces/releases/fixture-v1/qualification.json"
PAST = "sces/advisories/fixture-v1.json"
NEW = "sces/releases/fixture-v2/"
CLAIMS = NEW + "claims.json"
ADVISORY = "sces/advisories/fixture-v2.json"
INVALID = "sces/records/disposition/source-status--1.json"
NOW = "2026-11-22T23:00:00Z"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def fixture(policy, root):
    module = load_policy(policy)
    path = policy / "tests/sces/test_validation.py"
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == FIXTURE, "unexpected synthetic fixture")
    scope = {"__file__": str(path), "__name__": "transition_fixture"}
    with patch.dict(sys.modules, validate=module), patch.object(sys, "path", sys.path.copy()):
        exec(compile(raw, str(path), "exec"), scope)
    return scope["Fixture"](root), module


def synthetic(policy):
    module = load_policy(policy)
    original = module.Registry

    class Registry(original):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs, synthetic=True)

    module.Registry = Registry
    return module


def exercise(policy, root, logs):
    f, module = fixture(policy, root)
    put, encode = f.put, module.canonical

    def pin(path):
        return module.digest((root / path).read_bytes())

    def advisory(path):
        return encode(dict(report=dict(path=path, sha256=pin(path)), affected=f.selection["claims"],
                           reason="Synthetic withdrawal.", recorded=NOW))

    f.source["revalidation"]["due"] = "2027-01-01T00:00:00Z"
    f.reviews()
    f.freeze()
    f.check()
    f.git("add", "sces")
    f.git("commit", "-qm", "Synthetic release")
    predecessor = f.git("rev-parse", "HEAD")
    put(PAST, advisory(OLD))
    (root / POINTER).rename(root / "prior.json")
    require("no active publication" in f.check(write=False, base=predecessor), "prior withdrawal")
    f.git("add", "sces")
    f.git("commit", "-qm", "Synthetic withdrawal")
    base = f.git("rev-parse", "HEAD")

    def publish(release):
        f.selection.update(release=release, previous_report=dict(path=OLD, sha256=pin(OLD)))
        put(POINTER, encode(f.selection))
        f.check(base=base)

    publish("fixture-v2")
    session = shadow.Session(selection_pin=pin(POINTER))
    results = []

    def compare(name, warm, failure=None, instant=NOW):
        with patch.object(shadow, "datetime") as clock:
            clock.now.return_value = datetime.fromisoformat(instant)
            pair = session.compare(root, policy, base)
            clock.now.assert_called_once_with(timezone.utc)
        (logs / (name + ".json")).write_bytes(encode(pair))
        result, trace = pair["result"], pair["shadow"]
        hits = trace["witnesses"]
        require(pair["alternate"] == result and result["time"] == datetime.fromisoformat(instant).isoformat(),
                name + " result")
        expected = 6 if warm else 0
        require(len(hits) == expected and not pair["full"]["witnesses"] and
                trace["batch"] == 12 and "fallback" not in trace, name + " history or reuse")
        if failure:
            require(not result["ok"] and result["error"] == ["Invalid", failure]
                    and session.previous is None and session.decisions is None
                    and result["checks"] == ["registry", "history-and-publication"]
                    and "builds" not in result, name + " rejection " + str(result.get("error")))
        else:
            require(result["ok"] and len(result["builds"]) == 2 and result["releases"] == ["fixture-v1"]
                    and result["previous"] is None and len(trace["calls"]) == 12
                    and session.previous is not None, name + " success " + str(result.get("error")))
        results.append([name, expected, failure or "pass"])

    def challenge(name, path, data, failure):
        target = root / path
        original = target.read_bytes() if target.exists() else None
        if data is None:
            target.rename(root / "omitted.json")
        else:
            put(path, data)
        compare(name, True, failure)
        if data is None:
            (root / "omitted.json").rename(target)
        elif original is None:
            target.rename(root / (name + ".saved"))
        else:
            put(path, original)
        compare(name + "-recovery", False)

    with patch.object(shadow, "load_policy", synthetic), patch.object(
            shadow, "REPOSITORY", f.adoption["repository"]), patch.object(shadow, "coverage", return_value={}):
        compare("seed", False)
        compare("warm", True)
        challenge("withdraw", ADVISORY, advisory(NEW + "qualification.json"),
                  "withdrawn-release: fixture-v2")
        challenge("alter", CLAIMS, (root / CLAIMS).read_bytes() + b" ", "artifact-digest: " + CLAIMS)
        challenge("omit", CLAIMS, None, "incomplete-release: fixture-v2")
        challenge("history", PAST, (root / PAST).read_bytes() + b" ", "history-rewrite: " + PAST)
        status = dict(kind="disposition", id="source-status", revision=1,
                      target=dict(kind="source", id=f.source["id"], revision=1),
                      evidence="insufficient", verification="invalidated", finding="unknown",
                      reason="Synthetic withdrawal.", recorded=NOW)
        challenge("dependency", INVALID, encode(status), "inactive-evidence: controlling-source")
        compare("due", True, instant="2027-01-01T00:00:00Z")
        compare("expired-source", True, "stale-evidence: controlling-source", "2027-01-01T00:00:01Z")
        compare("clock-recovery", False)
        compare("expired-claim", True, "stale-claim: observed-property", "2027-11-22T23:00:01Z")
        compare("claim-recovery", False)
        (root / NEW).rename(root / "archived-v2")
        publish("fixture-v3")
        session.selection_pin = pin(POINTER)
        compare("repin", False)
        compare("repin-warm", True)
    return results


def run(policy, logs):
    logs.mkdir()
    with TemporaryDirectory() as temp, patch.dict(os.environ, GIT_AUTHOR_DATE=NOW,
            GIT_COMMITTER_DATE=NOW, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="commit.gpgsign",
            GIT_CONFIG_VALUE_0="false"):
        return exercise(policy.resolve(), Path(temp).resolve(), logs)


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), separators=(",", ":")))
