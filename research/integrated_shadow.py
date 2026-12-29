"""Pair fresh evidence checks with two complete offline candidate builds."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import commons_engine
from commons_engine import digest, encode
from . import plan_replay, scoped_package, scoped_review, shadow
from .ledger import ROOT
from .shadow_graph import DECISIONS, inventory

REPO = ROOT.parent
REPLAY = "e78ef2ba23fa871eeeecd1c07a0f78f6634d6a367acf2b6d0b81768a8ebd252c"
REVIEW = "13e80ce6801ca1a7a8d84a7eb08fd7657db860d8475d32cea4e264595153fee8"
OUTPUTS = {
    "branches": "f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25",
    "candidate": scoped_review.ARCHIVE, "comparison": REPLAY,
    "consumer": "a949f8b0cce79bbb5d8a42c5732f2a86a8b51ac7725aac0ef68a299fa3fbbea6",
    "inputs": "1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad",
    "plan": "18db2a5f86ca000cc62657f8ad1be0fd0dd0bdbbdedd2cee4ed7298424296109",
    "previous": "45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c",
    "receipt": "a914d0f5d3fd399ac6238accef90eaa8cc33b13ed264816c8b01c48b1c7c534e",
    "references": "edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46",
    "resolution": "78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09",
    "review": REVIEW,
}


def runtime():
    trees = {}
    for folder in (Path(commons_engine.__file__).resolve().parent, REPO / "measurement", ROOT):
        trees[folder.name] = {p.relative_to(folder).as_posix(): digest(p.read_bytes())
                              for p in sorted(folder.rglob("*.py"))}
    return trees


LOADED = runtime()


def build(result):
    """Never reuse downstream products. Each path consumes its own freshly evaluated ledger."""
    artifacts = {}
    try:
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            historical = folder / "second.zip"
            eligibility = result["eligible"], result["editions"]
            reports = scoped_package.from_decisions(eligibility, result["decisions"], historical)
            artifacts["previous"] = historical.read_bytes()
            for name, data in zip(("inputs", "resolution", "branches", "references"), reports, strict=True):
                artifacts[name] = encode(data)
            raw, receipt = scoped_package.package(*reports)
            artifacts["candidate"] = raw
            artifacts["receipt"] = encode(receipt)
            candidate = folder / "third.zip"
            candidate.write_bytes(raw)
            artifacts["review"] = encode(scoped_review.review(candidate))
            args = plan_replay.lab.request(candidate, folder)
            artifacts["consumer"] = args["inputs"][-1].path.read_bytes()
            artifacts["plan"] = args["plan"]
            artifacts["comparison"] = encode(plan_replay.compare(args))
            if digest(artifacts["review"]) != REVIEW or digest(artifacts["comparison"]) != REPLAY:
                raise ValueError("different integrated review")
    except (ValueError, KeyError, OSError, RecursionError) as exc:
        return artifacts, [type(exc).__name__, str(exc)]
    return artifacts, None


def run_path(result, folder):
    start = perf_counter_ns()
    products, error = build(result)
    folder.mkdir()
    for name, raw in products.items():
        (folder / name).write_bytes(raw)
    summary = dict(error=error, outputs={k: digest(v) for k, v in products.items()},
                   ns=perf_counter_ns() - start)
    if ({p.name for p in folder.iterdir()} != products.keys()
            or any((folder / name).read_bytes() != data for name, data in products.items())):
        raise shadow.Divergence("written output differs")
    (folder / "summary.json").write_bytes(encode(summary))
    return products, summary


def version():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO).decode().strip()


class Integrated:
    """Fail closed on interruption, invalid input, drift or non-equivalent output."""

    def __init__(self):
        self.session = shadow.Session(investigations=True)
        self.disabled = False

    def compare(self, policy, base, destination):
        if self.disabled:
            raise shadow.Divergence("restart after full recovery")
        self.disabled = True
        try:
            output = destination.resolve()
            if output.is_relative_to(REPO.resolve()):
                raise ValueError("write comparison records outside the source tree")
            output.mkdir()
            head = version()
            if runtime() != LOADED:
                raise shadow.Divergence("changed reader before comparison")
            paired = self.session.compare(REPO, policy, base)
            (output / "registry.json").write_text(json.dumps(paired, sort_keys=True) + "\n",
                                                   encoding="utf-8", newline="\n")
            if not paired["result"]["ok"]:
                raise ValueError("registry rejected candidate")
            left, full = run_path(paired["result"], output / "full")
            right, trial = run_path(paired["alternate"], output / "trial")
            if (left != right or full["error"] != trial["error"] or head != version()
                    or inventory(REPO) != paired["inputs"] or runtime() != LOADED
                    or paired["context"] != dict(shadow.environment(base), root=str(REPO))
                    or shadow.load_policy(policy).policy_bundle() != shadow.BUNDLE):
                raise shadow.Divergence("different integrated results or changed inputs")
            if full["error"] is not None:
                raise ValueError("both integrations rejected", full["error"])
            if full["outputs"] != OUTPUTS:
                raise shadow.Divergence("incomplete or different integrated inventory")
            checks = paired["shadow"]["investigations"]
            semantic = dict(paired["result"])
            instant = semantic.pop("time")
            comparable = digest(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode())
            summary = dict(head=head, base=base, manifest=digest(encode(paired["inputs"])),
                           log=digest((output / "registry.json").read_bytes()),
                           environment=digest(encode(paired["context"])),
                           runtime=runtime(), registry=paired["sha256"], instant=instant,
                           semantic=comparable, paths=len(semantic["inputs"]), history=len(semantic["history"]),
                           calls=len(paired["shadow"]["calls"]),
                           hits=sum(c["action"] == "reuse" for c in paired["shadow"]["calls"]),
                           full_registry_ns=paired["full"]["ns"], trial_registry_ns=paired["shadow"]["ns"],
                           schemas=len(paired["shadow"]["witnesses"]), batch=paired["shadow"].get("batch"),
                           reused=sorted(checks["reused"]), rebuilt=checks["rebuilt"],
                           full=full, trial=trial, authorization=None)
            (output / "summary.json").write_bytes(encode(summary))
            self.disabled = False
            return summary
        finally:
            if self.disabled:
                self.session.previous = self.session.decisions = None
                self.session.disabled = True


def reconcile(cold, warm):
    for phase in (cold, warm):
        if (not phase["history"] or phase["batch"] != phase["history"] or not phase["paths"]
                or phase["calls"] != 2 * phase["paths"] or
                any(phase[k]["outputs"] != OUTPUTS for k in ("full", "trial"))):
            raise ValueError("incomplete controls")
    if cold["hits"] or cold["schemas"] or cold["reused"] or set(cold["rebuilt"]) != DECISIONS.keys():
        raise ValueError("invalid cold control")
    if (warm["hits"] != warm["calls"] or warm["schemas"] != warm["paths"] or warm["rebuilt"]
            or set(warm["reused"]) != DECISIONS.keys()
            or any(cold[k] != warm[k] for k in ("head", "base", "manifest", "runtime", "semantic", "environment"))):
        raise ValueError("invalid warm control")
    return dict(cold=digest(encode(cold)), warm=digest(encode(warm)), authorization=None)


def main(policy, base, output):
    if output.resolve().is_relative_to(REPO.resolve()):
        raise ValueError("external output directory required")
    output.mkdir()
    session = Integrated()
    baseline = session.compare(policy, base, output / "cold")
    if baseline["schemas"] or baseline["reused"] or set(baseline["rebuilt"]) != DECISIONS.keys():
        raise ValueError("invalid cold control")
    print("cold", baseline["registry"], flush=True)
    repeat = session.compare(policy, base, output / "warm")
    record = reconcile(baseline, repeat)
    (output / "complete.json").write_bytes(encode(record))
    print("warm", repeat["registry"], flush=True)


if __name__ == "__main__":
    policy, base, destination = sys.argv[1:]
    main(Path(policy), base, Path(destination))
