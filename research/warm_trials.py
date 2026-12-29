"""Fork one verified clean seed for each adverse trial. Local comparison only."""

from copy import deepcopy
from pathlib import Path
import sys
from unittest.mock import patch

from . import shadow, shadow_graph, shadow_trials as trials
from .ledger import ROOT

MANIFEST = "warm-trials.psv"


def series(root, policy, wrong, specs):
    seed = shadow.Session(investigations=True)
    previous = {}
    for index, spec in enumerate(specs):
        mode = spec["mode"]
        if (index == 0) != (mode == "seed"):
            raise ValueError("first row must be the only seed")
        session = deepcopy(seed) if index else seed
        current = trials.edits(spec["edits"].split(), ROOT.parent)
        trials.apply(root, previous, current)
        base = trials.BASE
        if mode == "blind":
            # Suppress an actual dependency at the shadow graph boundary.
            # Neither the reference computation nor either result is patched.
            original = shadow_graph.graph

            def blind(records, ledger, context):
                return original(dict(records, **{"docs/target.md": seed.decisions[0]["02"][
                    "files"]["docs/target.md"]}), ledger, context)

            evaluate = shadow.evaluate

            def fault(*args, **kwargs):
                if kwargs["shadow"]:
                    with patch.object(shadow_graph, "graph", blind):
                        return evaluate(*args, **kwargs)
                return evaluate(*args, **kwargs)

            with patch.object(shadow, "evaluate", fault):
                outcome, report = trials.run_case(root, policy, base, session, "regular")
        elif mode in ("seed", "regular", "cache", "edge", "missing", "expired", "interrupt",
                      "selection", "reader", "policy"):
            outcome, report = trials.run_case(root, wrong if mode == "policy" else policy,
                                              base, session, mode)
        else:
            raise ValueError("unknown trial mode")
        criteria = dict(outcome=outcome == spec["expected"],
                        reset=outcome == "pass" or (session.previous is None and session.decisions is None))
        if index == 0 and (not session.previous or not session.decisions or outcome != "pass"):
            raise RuntimeError("unusable seed")
        if index and "result" in report:
            criteria["warm"] = bool(report["shadow"]["witnesses"])
        if mode == "blind":
            details = report.get("details", {})
            criteria["detected"] = (session.disabled and details.get("shadow", {}).get("ok")
                                    and not details["full"]["ok"])
        yield dict(spec=spec, base=base, criteria=criteria, outcome=outcome,
                   previous=sorted(previous), changes={k: shadow.fingerprint(v) if v is not None else None
                                                       for k, v in current.items()}, report=report)
        previous = current


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply pinned SCES checkout")
    with patch.object(trials, "MANIFEST", MANIFEST), patch.object(trials, "series", series):
        trials.main(Path(sys.argv[1]))
