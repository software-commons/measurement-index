"""Adjudicate domain controls without granting operation or publication authority."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys

from commons_engine import digest, encode

from .ledger import BRANCHES, ROOT, rows
from .projection_review import REGISTER, pinned
from .common_assessment import REPLAY

# Move an overbroad proposed role to explicit context or set it aside.
# The proposal and original observations remain immutable.
SAMPLE = {
    "challenge/sum-counterexample": {"finite-distinct": "identity-only"},
    "h05": {"scale-ordinal": "out-of-scope"},
    "l05": {"scale-ordinal": "out-of-scope"},
    "m03": {"guard-exclusion": "preserve-gap-only"},
    "s01": {"scale-ratio": "scale-only", "aggregate-allocation": "unverified-prerequisite",
            "finite-union": "overlap-warning"},
    "s02": {"scale-ratio": "scale-only", "aggregate-allocation": "unverified-prerequisite",
            "finite-union": "overlap-warning"},
    "s05": {"finite-union": "out-of-scope"},
    "w03": {"guard-exclusion": "preserve-gap-only"},
}


def restrict(proposal, review, restrictions):
    roles = deepcopy(proposal)
    if review != ("narrow" if restrictions else "accept"):
        raise ValueError("unresolved scientific decision")
    for label in restrictions:
        owners = [group for group in roles.values() if label in group]
        if len(owners) != 1 or owners[0].count(label) != 1:
            raise ValueError("ambiguous role restriction " + label)
        owners[0].remove(label)
    return roles


def assess(family, packet, register, projection):
    if family != "sample":
        raise ValueError("unreviewed family")
    if (digest(encode(register)) != REGISTER or digest(encode(projection)) != REPLAY or
            digest(encode(packet)) != register["reports"][family]):
        raise ValueError("changed domain review input")
    controls = {key: row for key, row in register["controls"].items() if row["family"] == family}
    if controls.keys() != packet["receipts"].keys():
        raise ValueError("control inventory mismatch")
    decisions = {}
    for item in rows(ROOT, family + "-science.psv", "control decision reason"):
        key = item["control"]
        if key in decisions or key not in controls:
            raise ValueError("unexpected control " + key)
        control = controls[key]
        slot = control["operation"]
        branch = control["branch"]
        binding = projection["bindings"][slot]
        if (binding["projection"] is not None or
                key not in binding["proposal"]["branches"][branch]["cases"] or
                digest(encode(packet["receipts"][key])) != control["receipt"]):
            raise ValueError("control linkage " + key)
        limits = SAMPLE.get(key, {})
        roles = restrict(control["proposed"], item["decision"], limits)
        labels = {claim for group in control["proposed"].values() for claim in group}
        for label in labels:
            source = packet["evidence"]["index"][label]
            claim = register["claims"][label]
            if (source["sha256"] != claim["sha256"] or source["record"] != claim["record"]
                    or binding["labels"][label] != str(claim["revision"])):
                raise ValueError("claim mismatch " + label)
        decisions[key] = dict(item, operation=slot, branch=branch, roles=roles, restrictions=limits,
                              origin=control["origin"], receipt=control["receipt"], boundary=control["boundary"])
    if decisions.keys() != controls.keys() or not SAMPLE.keys() <= decisions.keys():
        raise ValueError("incomplete review")
    operations = {}
    for name, dossier in packet["dossiers"].items():
        slot = "op/" + name
        binding = projection["bindings"][slot]
        proposal = binding["proposal"]
        if (set(proposal["branches"]) != set(BRANCHES) or not binding["supplemental_conflict"]
                or proposal["family"] != family):
            raise ValueError("incomplete sample branches")
        operations[slot] = dict(record=binding["record"], body=binding["body"],
                                profile=dossier["profile"], premises=proposal["task"]["premises"],
                                controls={b: r["cases"] for b, r in proposal["branches"].items()},
                                conflict=digest(encode(binding["supplemental_conflict"])))
    paths = ("control-reexecution.md", "control-reexecution.py", "sample_assessment.py",
             family + "-science.md", family + "-science.psv", family + "-assessment.md")
    return dict(scope="pre-seal-domain-research", family=family, register=REGISTER,
                packet=register["reports"][family], projection=REPLAY, operations=operations,
                decisions=decisions, counts=dict(Counter(x["decision"] for x in decisions.values())),
                review={n: digest((ROOT / n).read_bytes()) for n in paths},
                selection=None, approval=None)


if __name__ == "__main__":
    family, packet, register, projection = sys.argv[1:]
    joint = pinned(Path(register), REGISTER)
    report = assess(family, pinned(Path(packet), joint["reports"][family]),
                    joint, pinned(Path(projection), REPLAY))
    sys.stdout.buffer.write(encode(report))
