"""Adjudicate domain controls without granting operation or publication authority."""
from collections import Counter

from commons_engine import digest, encode

from .ledger import BRANCHES, ROOT, rows
from .projection_review import REGISTER
from .common_assessment import REPLAY
from .sample_assessment import restrict


def assess(family, packet, register, projection, restrictions, paths):
    if family not in ("scalar", "coordinate", "series"):
        raise ValueError("unknown research family")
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
        limits = restrictions.get(key, {})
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
    if decisions.keys() != controls.keys() or not restrictions.keys() <= decisions.keys():
        raise ValueError("incomplete review")
    operations = {}
    for name, dossier in packet["dossiers"].items():
        slot = "op/" + name
        binding = projection["bindings"][slot]
        proposal = binding["proposal"]
        if (set(proposal["branches"]) - {"conflict"} != set(BRANCHES) or
                ("conflict" in proposal["branches"]) == bool(binding["supplemental_conflict"])
                or proposal["family"] != family):
            raise ValueError("incomplete domain branches")
        operations[slot] = dict(record=binding["record"], body=binding["body"],
                                profile=dossier.get("profile"), premises=proposal["task"]["premises"],
                                controls={b: r["cases"] for b, r in proposal["branches"].items()},
                                supplement=(digest(encode(binding["supplemental_conflict"]))
                                            if binding["supplemental_conflict"] else None))
    paths = ("control-reexecution.md", "control-reexecution.py", "branch_assessment.py",
             "sample_assessment.py", family + "-science.md", family + "-science.psv", *paths)
    return dict(scope="pre-seal-domain-research", family=family, register=REGISTER,
                packet=register["reports"][family], projection=REPLAY, operations=operations,
                decisions=decisions, counts=dict(Counter(x["decision"] for x in decisions.values())),
                review={n: digest((ROOT / n).read_bytes()) for n in paths},
                selection=None, approval=None)
