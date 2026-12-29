"""Conditional event rate on exact, aligned subject-time supports."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, pointer, require
from .method import check_ref, consistent_pins
from .temporal import LIMIT, _union_duration

PROFILE = "measurement/exposure-rate/1"
PINS = ("method", "frame", "clock", "unit", "subject_kind", "event_rule",
        "identity_rule", "risk_rule", "capture_basis")


def _contains(intervals, time, math):
    """Find the first merged interval whose exclusive end exceeds time."""
    low, high = 0, len(intervals)
    while low < high:
        mid = (low + high) // 2
        if math.apply("compare", intervals[mid][1], time) <= 0:
            low = mid + 1
        else:
            high = mid
    return low < len(intervals) and math.apply("compare", intervals[low][0], time) <= 0


def _interval(row, path, math):
    fields(row, ("start", "end"), path)
    start, end = parse_rational(row["start"]), parse_rational(row["end"])
    require(math.apply("compare", start, end) < 0, path, "expected positive duration")
    return start, end


def rate(raw, expected_digest):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected exposure digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown exposure profile")
    fields(doc, ("profile", "basis", "window", "subjects", "events", "exposure",
                 "frame_gap", "capture_gap"), "")
    basis = doc["basis"]
    fields(basis, PINS, "/basis")
    for key in PINS:
        check_ref(basis[key], "/basis/" + key)
    consistent_pins(basis.values())
    gap = doc["capture_gap"]
    frame_gap = doc["frame_gap"]
    if frame_gap is not None:
        name(frame_gap, "/frame_gap")
    if gap is not None:
        name(gap, "/capture_gap")
    math = Arithmetic()
    begin, end = _interval(doc["window"], "/window", math)
    subjects, events = doc["subjects"], doc["events"]
    require(type(subjects) is dict and type(events) is list, "", "invalid enrollment")
    if max(len(subjects), len(events)) > LIMIT:
        raise UnsupportedOperation("exposure table limit")

    total = Fraction(0)
    supports, gaps, details = {}, {}, {}
    count = 0
    for subject in sorted(subjects):
        path = pointer("/subjects", name(subject, "/subjects"))
        entry = subjects[subject]
        fields(entry, ("intervals", "gap"), path)
        if entry["gap"] is not None:
            gaps[subject] = name(entry["gap"], path + "/gap")
        rows = entry["intervals"]
        require(type(rows) is list, path, "invalid intervals")
        count += len(rows)
        if count > LIMIT:
            raise UnsupportedOperation("exposure interval limit")
        intervals = []
        for i, row in enumerate(rows):
            loc = pointer(path + "/intervals", i)
            a, b = _interval(row, loc, math)
            require(math.apply("compare", a, begin) >= 0 and math.apply("compare", b, end) <= 0,
                    loc, "interval outside window")
            intervals.append((a, b))
        subtotal, merged = _union_duration(intervals, math)
        supports[subject] = merged
        total = math.apply("add", total, subtotal)
        details[subject] = dict(duration=render(subtotal),
                                intervals=[[render(a), render(b)] for a, b in merged])

    if doc["exposure"] is not None:
        declared = parse_rational(doc["exposure"])
        require(not gaps and frame_gap is None, "/exposure", "cannot certify total with incomplete support")
        require(math.apply("compare", declared, total) == 0, "/exposure", "inconsistent exposure")

    seen, pending = {}, []
    for i, row in enumerate(events):
        path = pointer("/events", i)
        fields(row, ("id", "subject", "time"), path)
        key = name(row["id"], path + "/id")
        subject = name(row["subject"], path + "/subject")
        require(subject in supports or frame_gap is not None, path, "unenrolled subject")
        time = parse_rational(row["time"])
        require(math.apply("compare", begin, time) <= 0 and math.apply("compare", time, end) < 0,
                path, "event outside window")
        if key in seen:
            require(seen[key] == (subject, time), path, "conflicting event identity")
            continue
        seen[key] = subject, time
        if subject not in supports:
            pending.append(key)
        elif not _contains(supports[subject], time, math):
            require(subject in gaps, path, "event outside subject support")
            pending.append(key)

    report = dict(record=pin, basis=basis, window=doc["window"], subjects=details,
                  supported_events=sorted(seen.keys() - set(pending)), pending=sorted(pending),
                  support_gaps=gaps, capture_gap=gap, frame_gap=frame_gap, known_exposure=render(total),
                  supported_count=len(seen)-len(pending))
    if gaps or gap is not None or frame_gap is not None:
        report.update(status="insufficient")
    elif not total:
        report.update(status="undefined", reason="zero-exposure")
    else:
        report.update(status="conditional", value=render(math.apply("divide", Fraction(len(seen)), total)))
    return dict(report, steps=math.used)
