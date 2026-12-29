"""Actual consecutive comparisons and divergent local history controls."""

from hashlib import sha1
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from . import shadow, shadow_trials as trials
from .ledger import ROOT

MANIFEST = "path-trials.psv"
LONGER = "bd88d4c82f866687ab88be3f43e84963fd627f99"
TREES = {"sibling": "0534f919f7325179b41fb12b9c65ee8316b4b26d",
         "longer": "937212b3dfc69f23ed75499831bfe7d991371800"}
EXTRA = "docs/mi-path-fixture.md"


def sibling(mode):
    stamp = "Synthetic fixture <fixture@example.invalid> 1609459200 +0000"
    raw = (f"tree {TREES[mode]}\nparent {trials.EARLY}\nauthor {stamp}\n"
           f"committer {stamp}\n\nSynthetic comparison only\n").encode()
    return sha1(f"commit {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest(), raw


def histories(root):
    bases = {"original": trials.BASE, "interrupt": trials.BASE}
    for mode, source in (("sibling", trials.BASE), ("longer", LONGER)):
        if trials.git(root, "rev-parse", source + "^{tree}") != TREES[mode]:
            raise ValueError("unexpected fixture tree")
        oid, raw = sibling(mode)
        actual = subprocess.check_output(["git", "-C", str(root), "hash-object", "-w", "-t",
                                          "commit", "--stdin"], input=raw).decode().strip()
        if actual != oid or trials.git(root, "merge-base", oid, trials.BASE) != trials.EARLY:
            raise ValueError("history fixture mismatch")
        bases[mode] = oid
    if trials.git(root, "merge-base", bases["sibling"], bases["longer"]) != trials.EARLY:
        raise ValueError("expected competing histories")
    return bases


def series(root, policy, wrong, specs):
    if (root / EXTRA).exists():
        raise ValueError("fixture collision")
    bases = histories(root)
    session = shadow.Session(investigations=True)
    previous = {}
    for spec in specs:
        labels = spec["edits"].split()
        current = trials.edits([k for k in labels if k != "extra"], ROOT.parent)
        if "extra" in labels:
            current[EXTRA] = b"Isolated path comparison.\n"
        trials.apply(root, previous, current)
        base = bases[spec["mode"]]
        if spec["mode"] == "interrupt":
            evaluate = shadow.evaluate
            completed = []

            def interrupt(*args, **kwargs):
                result, trace = evaluate(*args, **kwargs)
                completed.append((result, trace))
                if kwargs["shadow"]:
                    raise InterruptedError("after both evaluations")
                return result, trace

            with patch.object(shadow, "evaluate", interrupt):
                try:
                    session.compare(root, policy, base)
                except InterruptedError as error:
                    if str(error) != "after both evaluations" or len(completed) != 2:
                        raise
                else:
                    raise RuntimeError("missing interruption")
            outcome = "interrupt"
            report = dict(full=completed[0][0], alternate=completed[1][0],
                          full_trace=completed[0][1], trace=completed[1][1])
            criteria = dict(reset=session.previous is None and session.decisions is None,
                            equal=report["full"] == report["alternate"],
                            rejection=not report["full"]["ok"])
        else:
            outcome, report = trials.run_case(root, policy, base, session, "regular")
            hits = report["shadow"]["investigations"]["reused"]
            criteria = dict(reuse=len(hits) == int(spec["hits"]),
                            schemas=bool(report["shadow"]["witnesses"]) == bool(hits))
        criteria["outcome"] = outcome == spec["expected"]
        yield dict(spec=spec, base=base, criteria=criteria, outcome=outcome,
                   previous=sorted(previous), changes={k: shadow.fingerprint(v) for k, v in current.items()},
                   report=report)
        previous = current


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply pinned SCES checkout")
    with patch.object(trials, "MANIFEST", MANIFEST), patch.object(trials, "series", series):
        trials.main(Path(sys.argv[1]))
