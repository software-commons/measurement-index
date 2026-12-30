"""Differential local experiment. Every invocation runs the full pinned policy."""

from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import re
import sys
from time import perf_counter_ns

from .check_eligibility import BUNDLE, VALIDATOR, edition_report, eligible, load_policy
from .coverage import coverage
from .history_batch import history
from .shadow_graph import DECISIONS, Investigations, inventory

REPOSITORY = "software-commons/measurement-index"


def fingerprint(data):
    return sha256(data).hexdigest()


def impact(old, new):
    """Propagate additions, removals and changed inputs through both snapshots."""
    dependents = defaultdict(set)
    for graph in (old, new):
        for node, (_, inputs) in graph.items():
            for parent in inputs:
                dependents[parent].add(node)
    changed = {key for key in old.keys() | new.keys() if old.get(key) != new.get(key)}
    pending = list(changed)
    while pending:
        for child in dependents[pending.pop()] - changed:
            changed.add(child)
            pending.append(child)
    return changed


def graph(context, records):
    nodes = {"context": (context, ()), "policy": (BUNDLE, ("context",))}
    for path, raw in records.items():
        nodes[path] = (fingerprint(raw), ())
        nodes["schema/" + path] = (path.split("/")[2], ("policy", path))
    nodes["membership"] = (tuple(sorted(records)), tuple(sorted(records)))
    nodes["registry"] = (None, ("membership", *sorted("schema/" + k for k in records)))
    return nodes


def environment(base):
    from importlib.metadata import version
    return dict(base=base, policy=BUNDLE, validator=VALIDATOR,
                interpreter=sys.version, platform=sys.platform, machine=platform.machine(),
                executable=fingerprint(Path(sys.executable).read_bytes()),
                libraries={k: version(k) for k in ("attrs", "jsonschema", "pyrsistent")},
                reader=reader_files())


def reader_files():
    return {p.name: fingerprint(p.read_bytes())
            for p in sorted(Path(__file__).parent.glob("*.py"))}


LOADED = reader_files()


def snapshot(root):
    # Only regular record candidates are potential hits. The policy always
    # performs its own safe path check, scan and decode before looking up a hit.
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted((root / "sces/records").glob("*/*.json"))
            if p.is_file() and p.resolve() == p}


def evaluate(root, policy, base, now, hits, *, shadow, investigations=None, inspection=None):
    start = perf_counter_ns()
    trace = {"witnesses": {}, "calls": []}
    result = {"schema": [], "checks": [], "time": now.isoformat()}

    class Observed(policy.Registry):
        in_history = False

        def build(self, selection, selection_bytes):
            outputs = super().build(selection, selection_bytes)
            result.setdefault("builds", []).append(dict(
                selection=fingerprint(selection_bytes), claims=selection["claims"],
                outputs={name: fingerprint(raw) for name, raw in outputs.items()}))
            return outputs

        def file(self, relative):
            data = super().file(relative)
            if self.in_history:
                result["history"].append([relative, fingerprint(data)])
            return data

        def schema_check(self, name, value, label):
            result["schema"].append([name, label])
            if label.startswith("sces/records/"):
                data = self.file(label)
                pin = result.setdefault("inputs", {})[label] = fingerprint(data)
                reuse = shadow and name == label.split("/")[2] and hits.get(label) == data
                trace["calls"].append(dict(registry=result["checks"][-1], ordinal=len(result["schema"]),
                                           kind=name, path=label, sha256=pin, action="reuse" if reuse else "check"))
                if reuse:
                    trace["witnesses"][label] = pin
                    return
            super().schema_check(name, value, label)

        def check_history(self, commit):
            self.in_history = True
            result["history"] = []
            try:
                if shadow:
                    previous, releases = history(self, policy, commit, trace, super().check_history)
                else:
                    previous, releases = super().check_history(commit)
                result.update(previous=previous, releases=sorted(releases))
                return previous, releases
            finally:
                self.in_history = False

    def facts(registry):
        return dict(records=sorted(registry.records),
                    dispositions=sorted(registry.dispositions.items()),
                    edges=sorted((k, sorted(v)) for k, v in registry.graph.items()),
                    reviews=sorted(registry.active_reviews.items()))

    registry = None
    try:
        result["checks"].append("registry")
        registry = Observed(root, BUNDLE, now, repository=REPOSITORY)
        result["checks"].append("history-and-publication")
        result["publication"] = registry.validate_publication(base=base)
        result["checks"].append("eligible")
        # Use fresh review state, just as the standalone eligibility check does.
        review = Observed(root, BUNDLE, now, repository=REPOSITORY)
        result["eligible"] = eligible(review, now)
        result["checks"].append("edition-screen")
        result["editions"] = edition_report(review, result["eligible"])
        result["evidence"] = facts(review)
        result["checks"].append("coverage")
        historical = root if inspection is None else inspection
        if inspection is not None:
            from .edition_parity import supplement
            result["implementation"] = supplement(result)
        result["coverage"] = coverage(historical / "research")
        if investigations is not None:
            result["checks"].append("decision-basis")
            trace["investigations"] = investigations.trace
            target = result
            if inspection is not None:
                from .edition_parity import investigation_period
                prior = policy.Registry(historical, BUNDLE, now, repository=REPOSITORY)
                keys = eligible(prior, now)
                target = result["historical"] = investigation_period(
                    result, keys, edition_report(prior, keys))
            investigations.run(historical, target)
        result["ok"] = True
    except (ValueError, OSError, RecursionError) as exc:
        result.update(ok=False, error=[type(exc).__name__, str(exc)])
    if registry is not None:
        result["publication_evidence"] = facts(registry)
        result["files"] = {k: fingerprint(v) for k, v in registry.files.items()}
    trace["ns"] = perf_counter_ns() - start
    return result, trace


def attest(result, full, trial, hits, records):
    """Validate every reached record call, including the prefix on rejection."""
    calls = full["calls"]
    reached = [(i, kind, path) for i, (kind, path) in enumerate(result["schema"], 1)
               if path.startswith("sces/records/")]
    if len(calls) != len(reached):
        return False
    expected = []
    witnesses = {}
    for call, (i, kind, path) in zip(calls, reached, strict=True):
        if (path not in records or call["ordinal"] != i or call["kind"] != kind or call["path"] != path
                or call["action"] != "check" or call["sha256"] != fingerprint(records[path])):
            return False
        if path in hits:
            witnesses[path] = hits[path]
            expected.append(dict(call, action="reuse"))
        else:
            expected.append(call)
    if result["ok"]:
        for stage in ("registry", "eligible"):
            paths = [c["path"] for c in calls if c["registry"] == stage]
            if len(paths) != len(records) or set(paths) != records.keys():
                return False
        if len(calls) != 2 * len(records):
            return False
    return trial["calls"] == expected and trial["witnesses"] == witnesses


class Divergence(RuntimeError):
    pass


class Session:
    """One trusted process. No disk cache and no way to skip the full run."""

    def __init__(self, *, investigations=False, selection_pin=None, inspection=None):
        if inspection is not None and not (investigations and selection_pin):
            raise ValueError("inspection requires selected investigations")
        self.inspection = inspection
        self.previous = None
        self.disabled = False
        self.investigations = investigations
        self.selection_pin = selection_pin
        self.decisions = None

    def compare(self, root, policy_path, base):
        try:
            return self._compare(root, policy_path, base)
        except BaseException:
            self.previous = self.decisions = None
            raise

    def _compare(self, root, policy_path, base):
        prior, self.previous = self.previous, None  # interruption invalidates the baseline
        prior_decisions, self.decisions = self.decisions, None
        if self.disabled:
            raise Divergence("disabled after mismatch, use full validation")
        root = root.resolve(strict=True)
        if not re.fullmatch("[0-9a-f]{40}", base):
            raise ValueError("explicit trusted base required")
        context = environment(base)
        if self.investigations and context["reader"] != LOADED:
            self.disabled = True
            raise Divergence("restart with the current reader before comparing")
        manifest = inventory(root)
        context["root"] = str(root)
        selection = "sces/publication.json"
        present = [k for k in manifest if k.casefold().rstrip("/") == selection]
        if self.selection_pin is not None:
            if (not re.fullmatch("[a-f0-9]{64}", self.selection_pin)
                    or present != [selection] or manifest[selection] != self.selection_pin):
                raise ValueError("different active selection")
            context["selection"] = self.selection_pin
        elif (root / selection).exists() or present:
            raise ValueError("active selection outside shadow scope, run full validation")
        investigation_inputs = manifest
        options = {}
        if self.inspection is not None:
            from .edition_parity import reconcile
            investigation_inputs, context["inspection"] = reconcile(manifest, self.inspection)
            options["inspection"] = self.inspection
        records = snapshot(root)
        current = graph(context, records)
        old, inputs = prior or ({}, {})
        changed = impact(old, current)
        hits = {k: raw for k, raw in records.items()
                if "schema/" + k not in changed and inputs.get(k) == raw}
        now = datetime.now(timezone.utc)
        clean = Investigations(investigation_inputs, context) if self.investigations else None
        trial = Investigations(investigation_inputs, context, prior_decisions if prior else None) if clean else None
        official = load_policy(policy_path)
        full, full_trace = evaluate(root, official, base, now, {}, shadow=False, investigations=clean, **options)
        reader = load_policy(policy_path)
        alternate, trace = evaluate(root, reader, base, now, hits, shadow=True, investigations=trial, **options)
        a, b = official.canonical(full), reader.canonical(alternate)
        expected = {k: fingerprint(v) for k, v in hits.items()}
        current_context = dict(environment(base), root=str(root))
        if self.inspection is not None:
            _, current_context["inspection"] = reconcile(manifest, self.inspection)
        if self.selection_pin is not None:
            current_context["selection"] = self.selection_pin
        if (a != b or context != current_context
                or (self.selection_pin is not None and full["ok"] and
                    not selected_build(full, self.selection_pin, manifest))
                or inventory(root) != manifest or snapshot(root) != records
                or not attest(full, full_trace, trace, expected, records)):
            self.disabled = True
            raise Divergence({"full": full, "shadow": alternate, "trace": trace,
                              "full_trace": full_trace, "context": context, "inputs": manifest,
                              "expected": expected})
        if full["ok"] and full.get("inputs") == {
                k: fingerprint(v) for k, v in records.items()}:
            self.previous = (current, records)
            if clean:
                self.decisions = clean.baseline
        return dict(context=deepcopy(context), inputs=manifest, changed=sorted(changed), full=full_trace,
                    prior_graph=deepcopy(prior_decisions[0]) if prior_decisions else None,
                    snapshot_graph=deepcopy(clean.nodes) if clean else None,
                    exercised=bool(trace.get("batch")) and bool(trace["witnesses"]),
                    shadow=trace, result=full, alternate=alternate, sha256=fingerprint(a))


def selected_build(result, pin, manifest):
    builds = result.get("builds", [])
    if len(builds) != 2 or builds[0] != builds[1]:
        return False
    build = builds[0]
    return (build["selection"] == pin and bool(build["claims"]) and len(build["outputs"]) == 2
            and all(manifest.get(name) == result["files"].get(name) == digest
                    for name, digest in build["outputs"].items()))


def main():
    if len(sys.argv) != 3:
        raise SystemExit("supply the pinned SCES checkout and trusted base commit")
    session = Session(investigations=True)
    root = Path(__file__).resolve().parents[1]
    baseline = None
    for phase in ("cold", "warm"):
        report = session.compare(root, Path(sys.argv[1]), sys.argv[2])
        print(json.dumps(dict(phase=phase, **report), sort_keys=True))
        if not report["result"]["ok"]:
            raise SystemExit(1)
        decisions = report["shadow"]["investigations"]
        registry = dict(report["result"])
        registry.pop("time")
        if not registry["history"] or report["shadow"].get("batch") != len(registry["history"]):
            raise SystemExit("history control did not exercise full batch")
        current = (report["context"], report["inputs"], registry)
        if phase == "cold":
            if decisions["reused"] or report["shadow"]["witnesses"] or set(decisions["rebuilt"]) != DECISIONS.keys():
                raise SystemExit("cold control incomplete")
            baseline = current
        elif (baseline != current or len(report["shadow"]["witnesses"]) != len(registry["inputs"])
              or any(c["action"] != "reuse" for c in report["shadow"]["calls"])):
            raise SystemExit("different comparison scope or incomplete warm control")
        if phase == "warm" and (not report["exercised"] or decisions["rebuilt"] or
                                decisions["reused"].keys() != DECISIONS.keys()):
            raise SystemExit("positive control did not exercise all optimizations")


if __name__ == "__main__":
    main()
