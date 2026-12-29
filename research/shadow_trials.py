"""Isolated preselection trials. Never write into the checkout under review."""

from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from . import shadow
from .ledger import ROOT, rows
from .packet import encode

BASE = "562380b204d70c18d23c3af5b9b62c84e92f52a3"
EARLY = "fd924f1c2f48ab437f31061e286805867cbfcf69"
MANIFEST = "shadow-trials.psv"
CLAIM = "sces/records/claim/finite-center--1.json"
EDGE = "sces/records/dependency/finite-center-procedure--1.json"
DISPOSITION = "sces/records/disposition/operational-procedure--1.json"
SOURCE = "sces/records/source/jcgm-200-2012--1.json"
HISTORIC = "sces/records/claim/vim-measurand--1.json"
DOCS = {"target": "docs/target.md", "scope": "docs/observation-limits.md",
        "unrelated": "docs/definitions.md", "review": "research/decisions/challenge-review.md",
        "history": SOURCE, "claim": HISTORIC, "denominator": "docs/sample.md"}
MODES = {"regular", "early", "expired", "selection", "reader", "policy", "interrupt",
         "cache", "edge", "stale", "omission", "missing", "disabled"}


def edits(names, root):
    """All transforms use the fixed checkout, never outputs from a prior trial."""
    updates = {}

    def read(path):
        return (root / path).read_bytes()

    for label in names:
        if label == "none":
            continue
        if label == "denominator":
            path = DOCS[label]
            old = b"by the number of\nobservations"
            if read(path).count(old) != 1:
                raise ValueError("unexpected denominator")
            updates[path] = read(path).replace(old, b"by the number of\ndistinct values")
        elif label in DOCS:
            path = DOCS[label]
            updates[path] = read(path) + b"\n"
        elif label == "link":
            path = "research/claim-links.psv"
            old = b"Distinguish intended target and observed quantity"
            if read(path).count(old) != 1:
                raise ValueError("unexpected link")
            updates[path] = read(path).replace(old, old + b" in this scope")
        elif label == "withdraw":
            updates[DISPOSITION] = None
        elif label == "move":
            updates[CLAIM] = None
            updates["sces/records/claim/relocated--1.json"] = read(CLAIM)
        elif label == "alias":
            updates["sces/records/claim/z-alias--1.json"] = encode(
                dict(json.loads(read(CLAIM)), id="z-alias"))
        elif label == "incoming":
            edge = json.loads(read(EDGE))
            edge["basis"]["id"] = "vim-measurand"
            updates["sces/records/dependency/z-cross--1.json"] = encode(
                dict(edge, id="z-cross", relation="context"))
        elif label in ("cycle", "cross"):
            edge = json.loads(read(EDGE))
            edge["basis"]["id"] = "finite-center" if label == "cycle" else "unresolved-external"
            updates[EDGE] = encode(edge)
        elif label == "schema":
            claim = json.loads(read(CLAIM))
            del claim["statement"]
            updates[CLAIM] = encode(claim)
        elif label == "query":
            updates["research/discovery/extra-query.md"] = (
                b"`site:bipm.org JCGM 200 VIM vocabulary ordinal nominal measurand`\n")
        elif label == "selection":
            updates["sces/publication.json"] = b"{}\n"
        else:
            raise ValueError("unknown edit")
    return updates


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def apply(root, before, after):
    for name in sorted(before.keys() | after.keys()):
        path = root / name
        data = after[name] if name in after else (
            (ROOT.parent / name).read_bytes() if (ROOT.parent / name).exists() else None)
        if data is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(data)


def perturb(stack, mode, session):
    if mode == "expired":
        clock = stack.enter_context(patch.object(shadow, "datetime"))
        clock.now.return_value = datetime(2030, 1, 1, tzinfo=timezone.utc)
    elif mode == "reader":
        stack.enter_context(patch.object(shadow, "reader_files", return_value={}))
    elif mode == "interrupt":
        stack.enter_context(patch.object(shadow, "evaluate", side_effect=InterruptedError("injected")))
    elif mode in ("edge", "cache", "missing"):
        graph, values = session.decisions
        if mode == "edge":
            del graph["02"]["files"]["docs/target.md"]
        elif mode == "cache":
            values["01"] += b" "
        else:
            del values["01"]
    elif mode in ("stale", "omission"):
        original = shadow.evaluate

        def altered(*args, **kwargs):
            result, trace = original(*args, **kwargs)
            if kwargs["shadow"]:
                if mode == "stale":
                    if result["ok"]:
                        raise RuntimeError("missing rejection control")
                    result.update(ok=True)
                    del result["error"]
                else:
                    del result["snapshots"]["02"]
            return result, trace

        stack.enter_context(patch.object(shadow, "evaluate", altered))

def run_case(root, policy, base, session, mode):
    with ExitStack() as stack:
        perturb(stack, mode, session)
        try:
            report = session.compare(root, policy, base)
        except shadow.Divergence as exc:
            details = exc.args[0]
            outcome = "divergence" if isinstance(details, dict) else (
                "disabled" if str(exc).startswith("disabled") else "reader")
            if not session.disabled:
                raise RuntimeError("mismatch left reuse enabled")
            return outcome, dict(details=details)
        except InterruptedError:
            return "interrupt", {}
        except ValueError as exc:
            if str(exc).startswith("active selection outside"):
                return "selection", dict(error=str(exc))
            if str(exc) == "unexpected SCES validator":
                return "policy", dict(error=str(exc))
            raise
    result = report["result"]
    if result != report["alternate"]:
        raise RuntimeError("unmatched output")
    outcome = "pass" if result["ok"] else result["error"][1].split(":")[0]
    return outcome, report


def series(root, policy, wrong, specs):
    previous = {}
    session = shadow.Session(investigations=True)
    for spec in specs:
        mode = spec["mode"]
        if mode not in MODES:
            raise ValueError("unknown mode")
        if session.disabled and mode != "disabled":
            session = shadow.Session(investigations=True)
        current = edits(spec["edits"].split(), ROOT.parent)
        apply(root, previous, current)
        base = EARLY if mode == "early" else BASE
        outcome, report = run_case(root, wrong if mode == "policy" else policy, base, session, mode)
        trace = report.get("shadow", {})
        used = trace.get("investigations", {}).get("reused", {})
        criteria = dict(outcome=outcome == spec["expected"],
                        reuse=spec["hits"] == "-" or len(used) == int(spec["hits"]),
                        reset=outcome == "pass" or (session.previous is None and session.decisions is None))
        if mode in ("cache", "missing"):
            criteria["fallback"] = bool(trace.get("investigations", {}).get("fallback"))
        if mode == "edge":
            criteria["dirty"] = set(trace["investigations"]["rebuilt"]) == {"02", "D", "L"}
        if spec["id"] == "warm":
            criteria["schemas"] = bool(report["exercised"])
        yield dict(spec=spec, base=base, criteria=criteria, outcome=outcome,
                   previous=sorted(previous), changes={k: sha256(v).hexdigest() if v is not None else None
                                                       for k, v in current.items()}, report=report)
        previous = current


def main(policy):
    source = ROOT.parent.resolve()
    if git(source, "status", "--porcelain"):
        raise ValueError("use a clean committed source")
    candidate = git(source, "rev-parse", "HEAD")
    specs = list(rows(ROOT, MANIFEST, "id edits mode expected hits"))
    if len({row["id"] for row in specs}) != len(specs) or not specs:
        raise ValueError("incomplete manifest")
    manifest = sha256((ROOT / MANIFEST).read_bytes()).hexdigest()
    failures = []
    with TemporaryDirectory(prefix="mi-trials-", dir=source.parent) as folder:
        parent = Path(folder).resolve()
        root = parent / "fixture"
        wrong = parent / "wrong"
        path = wrong / "tools/sces/validate.py"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"# deliberate validator identity mismatch\n")
        git(source, "clone", "--quiet", "--local", "--no-hardlinks", "--no-checkout",
            "--single-branch", str(source), str(root))
        git(root, "checkout", "--quiet", "--detach", candidate)
        if git(root, "rev-parse", "HEAD") != candidate or git(root, "status", "--porcelain"):
            raise ValueError("fixture checkout mismatch")
        for entry in series(root, policy.resolve(), wrong, specs):
            name = entry["spec"]["id"]
            if not all(entry["criteria"].values()):
                failures.append(name)
            print(json.dumps(dict(candidate=candidate, manifest=manifest, **entry), sort_keys=True),
                  flush=True)
            print(name, entry["outcome"], entry["criteria"], file=sys.stderr, flush=True)
        if git(source, "rev-parse", "HEAD") != candidate or git(source, "status", "--porcelain"):
            raise ValueError("source changed during comparison")
    if failures:
        raise SystemExit("failed expectations " + str(failures))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply pinned SCES checkout")
    main(Path(sys.argv[1]))
