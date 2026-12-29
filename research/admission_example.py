"""Test issuers only. No approval or authority for an actual consumer."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime

from commons_engine import Approval, digest, encode
from measurement.admission import PROFILE, admit
from research.limits_example import pin
from research.product_example import (SEMANTICS, COMPUTATIONS, PROGRAM,
                                      edge, example, external, feature, project, write)

ALTERNATE = "c"*32


def stamp(time):
    return "2026-01-01T" + time + "Z"


class Clock(datetime):
    instant = stamp("10:30:00")

    @classmethod
    def now(cls, tz=None):
        return datetime.fromisoformat(cls.instant).astimezone(tz)


def packages(root, case="ready", replay=None):
    def make(owner, parent=None, association=None):
        profile, bodies = example(parent, owner)
        entries = profile["records"]
        if association:
            link = edge(PROGRAM, "formula", association)
            link.update(role="related", dependency=False)
            entries[PROGRAM]["links"].append(link)
            entries[ALTERNATE] = deepcopy(entries[PROGRAM])
            bodies[ALTERNATE] = deepcopy(bodies[PROGRAM])
        for record in entries.values():
            ops = record["operations"]
            ops["estimate"] = deepcopy(ops["derive"])
            if not parent and case == "undeclared":
                del ops["derive"]
            if association and case == "script":
                ops["derive"]["script"] = "publisher code"
        doc, files = project(owner, profile, bodies)
        doc["evidence"]["fixture"]["status"] = (
            "conflicting" if not parent and case == "conflict" else "supported")
        doc["evidence"]["read"] = dict(doc["evidence"]["fixture"],
                                      status="withdrawn" if not parent and case == "gap" else "supported")
        doc["rules"]["operations"]["lookup"]["evidence"] = ["read"]
        source = write(root, owner, doc, files)
        receipt = dict(status="approved", engine="1.1.1", dataset=owner, edition=doc["edition"],
                       document=source.sha256, policy="1"*64, report="2"*64,
                       review=("4" if case == "other-receipt" and not parent else "3")*64,
                       until=stamp("12:00:00"), evidence=digest(encode(doc["evidence"])))
        receipt["from"] = stamp("09:00:00")
        at = replay
        if not parent and case in ("mixed", "skew"):
            at = None if case == "mixed" else stamp("10:15:01")
        raw = encode(receipt)
        return replace(source, approval=Approval(raw, expected_sha256=digest(raw), replay_at=at))

    base = make("foundation")
    parent = external(base, "foundation")
    related = make("related", parent)
    domain = make("consumer", parent, external(related, "related"))
    return [base, related, domain]


def request(root, case="ready", replay=None):
    return dict(inputs=packages(root, case, replay), key=PROGRAM, operation="derive",
                raw=encode({"x": 1}), use="lab", installed={"derive": pin("local"), "estimate": pin("local")},
                semantics=SEMANTICS | {feature("format-hint")}, computations=COMPUTATIONS,
                replay_at=replay)


def grant(args, **changes):
    pending = admit(**args)
    decision = dict(profile=PROFILE, scope=pending["scope_sha256"], decision="approved",
                    review=pin("scientific-review"), until=stamp("11:00:00"))
    decision["from"] = stamp("10:00:00")
    decision.update(changes)
    raw = encode(decision)
    return dict(args, decision=raw, trusted=digest(raw))
