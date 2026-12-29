"""Ask the pinned SCES registry to assess reviewed candidate claims before selection."""

from calendar import monthrange
from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import sys

EDITION_LIMIT = "2026-12-28T23:36:41Z"
# Exact inspected revisions. Later evidence requires its own decision.
DISCOVERY_ONLY = frozenset(("claim", key, 1) for key in (
    "metrology-single", "operational-calibration", "inference-perturb", "composite-importance",
    "process-need", "process-validity", "process-tailoring", "sensitivity-cluster"))
DISCOVERY_SOURCES = frozenset(("source", key, 1) for key in (
    "iso-process-2017", "iso-5725-1-2023", "becker-2017", "tal-2017"))
VALIDATOR = "d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f"
BUNDLE = "14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce"


def load_policy(policy):
    path = (policy / "tools/sces/validate.py").resolve(strict=True)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != VALIDATOR:
        raise ValueError("unexpected SCES validator")
    spec = spec_from_file_location("measurement_sces", path)
    module = module_from_spec(spec)
    # Execute only the exact reviewed validator bytes, never a cached module.
    exec(compile(raw, str(path), "exec"), module.__dict__)
    if module.policy_bundle() != BUNDLE:
        raise ValueError("unexpected SCES bundle")
    return module


def eligible(registry, now):
    candidates = []
    for key, state in sorted(registry.dispositions.items()):
        if (key[0] == "claim" and state["verification"] == "independently-reviewed"
                and state["evidence"] == "supported"):
            registry.check_eligibility(key, now)
            candidates.append(key)
    return candidates


def date_state(stamp):
    """Compare the whole reported publication period to the MI-1 discovery limit."""
    limit = datetime.fromisoformat(EDITION_LIMIT)
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", stamp):
            return "within" if datetime.fromisoformat(stamp) <= limit else "later"
        if not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", stamp):
            return "unresolved"
        parts = list(map(int, stamp.split("-")))
        year, month, day = (parts + [1, 1])[:3]
        first = datetime(year, month, day, tzinfo=timezone.utc)
        month = first.month if len(parts) >= 2 else 12
        day = first.day if len(parts) == 3 else monthrange(first.year, month)[1]
        last = first.replace(month=month, day=day, hour=23, minute=59, second=59, microsecond=999999)
    except ValueError:
        return "unresolved"
    if first > limit:
        return "later"
    return "within" if last <= limit else "unresolved"


def edition_report(registry, keys):
    """Trace all dependencies, including upstream sources and counterevidence."""
    rows = []
    for claim in keys:
        seen, pending = set(), [claim]
        sources = []
        while pending:
            node = pending.pop()
            if node in seen:
                continue
            seen.add(node)
            record = registry.records[node]
            if node[0] == "source":
                stamp = record["published"]
                sources.append(dict(source=node, published=stamp, status=date_state(stamp)))
            pending.extend(registry.graph.get(node, ()))
        rows.append(dict(claim=claim, discovery_only=sorted(seen & (DISCOVERY_ONLY | DISCOVERY_SOURCES)),
                         sources=sorted(sources, key=lambda x: x["source"]),
                         pending=not sources or any(x["status"] != "within" for x in sources)))
    return rows


def require_editions(report, claims):
    claims = set(claims)
    restricted = sorted(key for row in report if row["claim"] in claims
                        for key in row.get("discovery_only", ()))
    if restricted or claims & DISCOVERY_ONLY:
        raise ValueError(f"discovery-only premise {sorted(set(restricted) | (claims & DISCOVERY_ONLY))}")
    cleared = {row["claim"] for row in report if not row["pending"]}
    blocked = sorted(set(claims) - cleared)
    if blocked:
        raise ValueError(f"unresolved or out-of-frame editions for {blocked}")


def assess(root, policy):
    module = load_policy(policy)
    now = datetime.now(timezone.utc)
    registry = module.Registry(root, BUNDLE, now, repository="software-commons/measurement-index")
    charter = (root / "research/charter.md").read_text(encoding="utf-8")
    if f"Discovery frame through {EDITION_LIMIT}." not in charter:
        raise ValueError("review discovery boundary against charter")
    keys = eligible(registry, now)
    report = edition_report(registry, keys)
    if module.checked_path(root, "sces/publication.json").exists():
        selection = registry.json_file("sces/publication.json", "selection")
        require_editions(report, [module.key(row) for row in selection["claims"]])
    return keys, report


def check(root, policy):
    return assess(root, policy)[0]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply the pinned SCES checkout")
    keys, report = assess(Path(__file__).resolve().parents[1], Path(sys.argv[1]))
    for row in report:
        _, name, revision = row["claim"]
        if row["discovery_only"]:
            print(f"{name} r{revision} - discovery only {row['discovery_only']}")
            continue
        issues = [f"{x['source'][1]} r{x['source'][2]} {x['status']}"
                  for x in row["sources"] if x["status"] != "within"]
        label = ", ".join(issues) or ("missing source" if row["pending"] else "within date frame")
        print(f"{name} r{revision} - {label}")
    pending = sum(row["pending"] for row in report)
    restricted = sum(bool(row["discovery_only"]) for row in report)
    print(f"{len(keys)} SCES eligible, {restricted} discovery only, "
          f"{pending} pending edition review. No release decision.")
