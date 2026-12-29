"""Join conditional findings to effective roles, scope, receipts and conflict probes."""

from collections import Counter
from pathlib import Path
import sys

from commons_engine import encode, parse
from .dispositions import GROUPS, report
from .obligation_review import check, pin, read_bodies
from .reader_replay import ROWS, verified

REPLAY = "23b4cb921a93d9668688c7ef763c1aeffd5496d527c8ae8e348c06c4461630bb"
FAMILIES = ("scalar", "sample", "series", "coordinate", "common")


def verify_control(op, family, key, scope, control, entry, receipt):
    check(control["operation"] == op and control["family"] == family, "wrong target")
    expected = op if control["branch"] == "conflict" else op + "/" + control["branch"]
    check(key == expected, "wrong branch")
    check(receipt["scope"] == scope, "different replay scope")
    check(pin(control) == entry["review"] == receipt["review"]
          and control["receipt"] == entry["receipt"] == receipt["receipt"]
          and control["decision"] == entry["decision"] == receipt["restriction"]
          and any(control["roles"].values()) == entry["roles"] == receipt["roles"]
          and control["coupled_rejection"] == entry["coupled"]
          and all(control[k] == receipt[k] for k in ("operation", "branch", "origin")),
          "different review or replay")


def verify_use(op, link, bindings):
    item = bindings.get((link["path"], link["index"]))
    if link["state"] == "withheld":
        check(item is None, "withheld occurrence restored")
    else:
        check(link["state"] == "retained" and item is not None
              and pin(item) == link["binding"] and item.get("control") == link["control"]
              and item["operation"] == op, "different retained use")


def audit(archive, ledger, replay):
    bodies = read_bodies(archive.read_bytes())
    rows = parse(verified(ledger, ROWS))["rows"]
    decisions = report(ledger)["rows"]
    receipts = parse(verified(replay, REPLAY))["controls"]
    bindings = {}
    for path, claim in bodies["specification"]["bindings"].items():
        for item in claim["uses"]:
            index = path, item["original_index"]
            check(index not in bindings, "repeated occurrence")
            bindings[index] = item
    controls, roots, slots = {}, {}, {}
    counts = Counter()
    for family in FAMILIES:
        for key in sorted(GROUPS[family]):
            row = rows[key]
            decision = decisions[key]
            check(decision["review"] == family and decision["scope"] == row["scope"]
                  and decision["status"] == "conditional-investigation", "unreviewed slot")
            slots[key] = decision
            op = "/".join(key.split("/")[:2])
            body = bodies[op]
            if key == op:
                check(pin(body) == row["body"], "body mismatch")
                extra = row["supplemental_conflict"]
                check(extra == body["supplemental_conflict"]
                      and bool(extra) != bool(row["controls"]), "incorrect conflict coverage")
                counts["supplements"] += bool(extra)
                for link in row["uses"]:
                    verify_use(op, link, bindings)
                    counts[link["state"]] += 1
                roots[op] = dict(uses=row["uses"], supplement=extra, premises=row["premises"])
            else:
                check(row["controls"], "empty branch")
            for name, entry in row["controls"].items():
                check(name not in controls, "duplicate control")
                control = body["controls"][name]
                verify_control(op, family, key, row["scope"], control, entry, receipts[name])
                counts["local"] += not entry["roles"]
                counts["diagnostics"] += bool(entry["diagnostic"])
                controls[name] = dict(slot=key, roles=control["roles"], evidence=entry)
    check(set(controls) == {name for op in roots for name in bodies[op]["controls"]}
          and (len(roots), len(slots), len(controls)) == (46, 322, 376), "coverage")
    check(counts == dict(supplements=11, local=31, diagnostics=26,
                         retained=1196, withheld=31), "role coverage")
    return dict(roots=roots, slots=slots, controls=controls, counts=dict(counts),
                original=ROWS, replay=REPLAY, authority=None)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(audit(*map(Path, sys.argv[1:]))))
