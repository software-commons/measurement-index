"""Compare active predecessor history in the bounded SCES synthetic fixture."""
from datetime import datetime
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research.selection_checks.transitions import (
    fixture, synthetic, shadow, require, NOW, POINTER, OLD,
)

STEPS = (
    ("original", "pass", 0),
    ("warm", "pass", 6),
    ("rewrite", "release-rewrite", 0),
    ("recover", "pass", 0),
    ("no-link", "release-predecessor", 0),
    ("successor", "pass", 0),
    ("repeat", "pass", 6),
)


def run(policy, logs):
    logs.mkdir()
    with TemporaryDirectory() as temp, patch.dict(os.environ, GIT_AUTHOR_DATE=NOW,
            GIT_COMMITTER_DATE=NOW, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="commit.gpgsign",
            GIT_CONFIG_VALUE_0="false"):
        root = Path(temp).resolve()
        f, module = fixture(policy.resolve(), root)
        f.reviews()
        f.freeze()
        f.check()
        f.git("add", "sces")
        f.git("commit", "-qm", "Synthetic active predecessor")
        base = f.git("rev-parse", "HEAD")
        first = dict(f.selection)
        second = dict(first, release="fixture-v2")
        prior = dict(path=OLD, sha256=module.digest((root / OLD).read_bytes()))
        session = shadow.Session()
        with patch.object(shadow, "load_policy", synthetic), patch.object(
                shadow, "REPOSITORY", f.adoption["repository"]), patch.object(
                shadow, "coverage", return_value={}), patch.object(shadow, "datetime") as clock:
            clock.now.return_value = datetime.fromisoformat(NOW)
            for name, outcome, hits in STEPS:
                choice = first
                if name == "rewrite":
                    choice = dict(first, scope="Changed synthetic scope")
                elif name == "no-link":
                    choice = second
                elif name in ("successor", "repeat"):
                    choice = dict(second, previous_report=prior)
                data = module.canonical(choice)
                f.put(POINTER, data)
                if name == "successor":
                    f.check(base=base)
                session.selection_pin = module.digest(data)
                pair = session.compare(root, policy, base)
                raw = module.canonical(pair)
                (logs / (name + ".json")).write_bytes(raw)
                result, trial = pair["result"], pair["shadow"]
                require(result == pair["alternate"] and result["previous"] == first
                        and result["releases"] == ["fixture-v1"] and len(result["history"]) == 11
                        and trial["batch"] == 11 and "fallback" not in trial
                        and len(trial["witnesses"]) == hits and not pair["full"]["witnesses"], name)
                if outcome == "pass":
                    require(result["ok"] and len(result["builds"]) == 2
                            and result["builds"][0]["selection"] == session.selection_pin
                            and session.previous is not None, name + " acceptance")
                else:
                    require(not result["ok"] and result["error"] == ["Invalid", outcome + ": " + choice["release"]]
                            and "builds" not in result and session.previous is None, name + " rejection")
                print(name, outcome, module.digest(raw), flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
