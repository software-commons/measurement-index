"""Check a pair of evidence runs before assembling either packet."""

from datetime import datetime


def require_separate_runs(research, review):
    """Preflight a pair before writing. The pinned SCES validator remains authoritative."""
    if (research["phase"], review["phase"]) != ("research", "independent-review"):
        raise ValueError("wrong assessment order")
    first, second = research["run"], review["run"]
    times = [datetime.fromisoformat(run[key]) for run in (first, second)
             for key in ("started", "completed")]
    if any(t.utcoffset() is None for t in times) or times != sorted(times):
        raise ValueError("unverified or overlapping assessment times")
    if (first["execution"] == second["execution"] or research["id"] == review["id"] or
            {r["capture"] for r in research["receipts"]} & {r["capture"] for r in review["receipts"]}):
        raise ValueError("reused assessment execution, trace or receipt")
