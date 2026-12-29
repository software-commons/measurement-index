"""Supplementary falsification against a detached, pinned preselection tree."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research import shadow, shadow_graph, shadow_trials as trials
from research.trial_audit import audit_pair

HEAD = "3f2fa5dd9f64f29f7c81e4818d579b15a8ffdbb1"
STEPS = (
    ("seed", "none", "pass", 0),
    ("target-compound", "target unrelated", "changed investigation inputs", 4),
    ("restore", "none", "pass", 0),
    ("late", "none", "divergence", 4),
    ("blocked", "none", "disabled", 0),
    ("restart", "none", "pass", 0),
    ("warm", "unrelated", "pass", 37),
)


def require(value, message):
    if not value:
        raise ValueError(message)


def drift(*args, **kwargs):
    # Change only the trial's live declaration, after planning. Keep the
    # snapshot implementation, eligibility and reference path untouched.
    def inject(root, eligibility, ledger, capture):
        def changed(subject, files, *rest):
            if subject == "02":
                files = [*files, files[0]]
            return capture(subject, files, *rest)
        return resolve(root, eligibility, ledger, changed)

    resolve = shadow_graph._resolve
    if kwargs["shadow"]:
        with patch.object(shadow_graph, "_resolve", inject):
            return original(*args, **kwargs)
    return original(*args, **kwargs)


original = shadow.evaluate


def run(repo, policy, dest):
    dest.mkdir()
    git = trials.git
    require(git(repo, "rev-parse", "HEAD") == HEAD and not git(repo, "status", "--porcelain"),
            "expected original clean source")
    with TemporaryDirectory(dir=dest) as temp:
        root = Path(temp).resolve() / "tree"
        git(repo, "clone", "--quiet", "--local", "--no-hardlinks", "--no-checkout",
            "--single-branch", str(repo), str(root))
        git(root, "checkout", "--quiet", "--detach", HEAD)
        require(not git(root, "status", "--porcelain") and git(root, "rev-parse", "HEAD") == HEAD,
                "different tree")
        previous, edits = None, {}
        for name, change, expected, hits in STEPS:
            if name in {"seed", "restart"}:
                session = shadow.Session(investigations=True)
            current = trials.edits(change.split(), repo)
            trials.apply(root, edits, current)
            edits = current
            with patch.object(shadow, "evaluate", drift if name == "late" else original):
                outcome, report = trials.run_case(root, policy, trials.BASE, session, "regular")
            raw = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
            (dest / (name + ".json")).write_bytes(raw)
            print(name, outcome, shadow.fingerprint(raw), flush=True)
            require(outcome == expected, "unexpected result " + name)
            if expected in ("disabled", "divergence"):
                require(session.disabled, "reuse still enabled")
                if name == "late":
                    details = report["details"]
                    trace = details["trace"]["investigations"]
                    require(details["full"]["ok"] and not details["shadow"]["ok"]
                            and trace.get("fallback") == "different live read set at 02"
                            and len(trace["reused"]) == hits and trace["rebuilt"] == ["02"]
                            and details["shadow"]["checks"][-1] == "investigation/02"
                            and details["shadow"]["error"][1].startswith("ambiguous input "),
                            "missed live dependency change")
            else:
                item = audit_pair(report, previous, dict(id=name, mode="regular", hits=str(hits)))
                require(item["outcome"] == expected and item["schemas"] == (1336 if hits else 0),
                        "incorrect witnesses")
                if name == "target-compound":
                    require(item["checks"][-1] == "investigation/02", "masked target")
            previous = report if outcome == "pass" else None
            if not previous:
                require(session.previous is None and session.decisions is None, "stale cache")


if __name__ == "__main__":
    run(trials.ROOT.parent.resolve(), *(Path(arg).resolve() for arg in sys.argv[1:]))
