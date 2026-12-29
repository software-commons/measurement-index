"""Verify consecutive history comparisons, including the interrupted pair."""

from hashlib import sha256
import json
from pathlib import Path
import sys

from .ledger import ROOT, build, rows
from .packet import encode
from .path_trials import EXTRA, LONGER, MANIFEST
from .trial_audit import (BASE, BUNDLE, VALIDATOR, audit_pair, canonical, check_inventory,
                          committed, digest, expected_edits, require, warm_witnesses)

FROZEN = "3a523a0e81dc4e5ca618f0610087add8eb277e337b9c0ddddf637f027163c84e"
BASES = {"original": BASE, "interrupt": BASE, "sibling": "73b895f571910e725c8052b642a1604bc4252ef0",
         "longer": "f6ed3f23ca12b92d571f232a0ce3fb74a9e29206"}


def protected(commit):
    return sorted(k for k in committed(commit) if not k.endswith("/") and k.startswith((
        "sces/records/", "sces/artifacts/", "sces/releases/", "sces/advisories/")))


def interrupted(row, previous, expected):
    report = row["report"]
    full = report["full"]
    require(full["time"] != previous["result"]["time"] and not full["ok"] and
            full["error"] == ["ValueError", "changed investigation inputs"], "wrong interruption")
    return dict(result=full, alternate=report["alternate"], full=report["full_trace"],
                shadow=report["trace"], inputs=expected, context=previous["context"],
                sha256=digest(canonical(full)))


def audit(stream, candidate):
    require(digest((ROOT / MANIFEST).read_bytes()) == FROZEN, "changed path manifest")
    require(len(candidate) == 40 and all(c in "0123456789abcdef" for c in candidate), "candidate")
    original = committed(candidate)
    for file in ("shadow_trials.py", MANIFEST, "path_trials.py", "decision_basis.py", "packet.py"):
        require(original["research/" + file] == digest((ROOT / file).read_bytes()), "tool drift")
    readers = {p.split("/")[1]: v for p, v in original.items()
               if p.startswith("research/") and p.count("/") == 1 and p.endswith(".py")}
    obligations = build()
    short, longer = protected(BASE), protected(LONGER)
    require(len(short) == 23 and len(longer) == 52 and set(short) < set(longer), "history sizes")
    history = {BASE: short, BASES["sibling"]: short, BASES["longer"]: longer}
    previous = machine = None
    last = []
    summary, states = {}, {}
    log = sha256()
    for spec in rows(ROOT, MANIFEST, "id edits mode expected hits"):
        line = stream.readline()
        require(line.endswith(b"\n"), "incomplete trial")
        log.update(line)
        row = json.loads(line)
        name = spec["id"]
        base = BASES[spec["mode"]]
        require(row["spec"] == spec and name not in summary and row["base"] == base, "sequence")
        require(row["candidate"] == candidate and row["manifest"] == FROZEN, "identity mismatch")
        labels = spec["edits"].split()
        edits = expected_edits(dict(edits=" ".join(k for k in labels if k != "extra")), original)
        if "extra" in labels:
            require(EXTRA not in original, "fixture collision")
            edits[EXTRA] = digest(b"Isolated path comparison.\n")
        require(edits == row["changes"] and row["previous"] == last, "edit path")
        last = sorted(edits)
        inputs = original | edits
        stop = name == "break"
        report = interrupted(row, previous, inputs) if stop else row["report"]
        context = report["context"]
        require(context["policy"] == BUNDLE and context["reader"] == readers and
                context["validator"] == VALIDATOR and context["base"] == base, "context drift")
        if machine is None:
            machine = context
        require(context == dict(machine, base=base) and report["inputs"] == inputs, "inputs")
        case = dict(spec, id="related", hits="4") if stop else spec
        check_inventory(case, report, obligations, history)
        item = audit_pair(report, previous, case)
        if case["hits"] != "0":
            warm_witnesses(previous, report, "related" if stop else "warm")
        require(report["shadow"]["batch"] == len(history[base]), "missing history reads")
        if stop:
            require(item["outcome"] == "changed investigation inputs", "interruption diagnostic")
            item["outcome"] = "interrupt"
        require(item["outcome"] == spec["expected"] == row["outcome"], "wrong outcome")
        criteria = {"reset", "equal", "rejection", "outcome"} if stop else {"reuse", "schemas", "outcome"}
        require(row["criteria"] == dict.fromkeys(criteria, True), "failed trial")
        summary[name] = item
        # Compare across calls only after checking exact clocks within each pair.
        states[name] = (digest(canonical(inputs)), digest(canonical(dict(report["result"], time=None))))
        previous = None if stop else report
    require(not stream.read(1) and len(summary) == 13, "extra or missing case")
    for group in (("seed", "back", "restore", "final"),
                  ("first-ab", "first-ba", "equal-tree", "original"), ("other-tree", "other-warm")):
        require(len({states[k] for k in group}) == 1, "path-dependent result")
    return dict(candidate=candidate, manifest=FROZEN, log=log.hexdigest(), cases=summary,
                status="preselection experiment only")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("supply the exact JSONL file and expected candidate commit")
    with Path(sys.argv[1]).open("rb") as stream:
        sys.stdout.buffer.write(encode(audit(stream, sys.argv[2])))
