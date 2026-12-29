"""Independent local duration checks. Run from Measurement Index with -I -B and third ZIP and rows paths."""

from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("assertions required")
sys.path.insert(0, str(Path.cwd()))
from commons_engine import DataError, UnsupportedOperation, VERSION
from measurement.elapsed import elapsed
from research.elapsed_checks import verify


def encode(x):
    return (json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(x):
    return sha256(x).hexdigest()


def pin(x):
    return digest(encode(x))


def num(x):
    return F(int(x["numerator"]), int(x["denominator"]))


assert VERSION == "1.1.1"
archive, rows = map(Path, sys.argv[1:])
raw = archive.read_bytes()
assert digest(raw) == "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
oracle = Path("research/elapsed-oracle.md").read_bytes()
assert digest(oracle) == "df4c9ec37781a46cbb754b9483ec3d06738cbc583badf6788fcd7bf9d4381b43"
with ZipFile(BytesIO(raw)) as z:
    bodies = [json.loads(z.read(k)) for k in z.namelist() if k.startswith("measurement/records/")]
duration, = [b for b in bodies if b["selector"] == "ref/duration"]
assert pin(duration) == "b8e7786f47d2d66cfe4232c0653a3e616b555ca5334a870f9641e5217fd89e64"
reference = duration["definition"].encode()
claims = {}
for item in json.loads(reference)["evidence"]:
    ref = item["claim"]
    key = ref["id"], ref["revision"]
    data = Path(f"sces/records/claim/{key[0]}--{key[1]}.json").read_bytes()
    assert digest(data) == ref["sha256"]
    claims[key] = data
assert len(claims) == 6
table = {}
for line in oracle.decode().splitlines():
    if line.startswith("| ") and len(line.split("|")[1].strip()) == 1:
        case, start, stop, levels, reason = (cell.strip() for cell in line.split("|")[1:-1])
        table[case] = (start, stop, levels)
assert sorted(table) == list("ABCDEFGHIJKLMNOP")


def decode(text):
    if text == "unobserved":
        return None
    x, unit = text.removeprefix("bound ").split()
    return F(x.replace("−", "-")), unit


def coordinate(point):
    if point is None:
        return None
    x, unit = point
    return {"X": (x - 3) / 2, "Y": x / 4 + 2, "T": x, "Z": None}[unit]


def point(data):
    if "status" in data["value"]:
        assert data["value"]["status"] == "unobserved"
        return None
    return num(data["value"]), data["unit"]


result = verify(archive, rows)
assert result["approval"] is None and result["synthetic"]
assert result["challenges"].keys() == table.keys()
for label, (start, stop, levels) in table.items():
    run = result["challenges"][label]
    d, r = run["request"], run["result"]
    assert point(d["start"]) == decode(start) and point(d["stop"]) == decode(stop)
    assert d["endpoint"] == ("right-censor" if stop.startswith("bound ") else "end")
    assert r["authority"] == "conditional" and r["request"] == pin(d)
    assert r["definition"] == digest(reference) and r["method"] == pin(r["plan"])
    assert r["checks"] == d["checks"] and r["support"] == d["support"]
    expected = "conditional" if label in "ABCEFGH" else "invalid" if label in "DKMP" else "insufficient"
    assert expected == r["status"]
    assert ("value" in r) == (expected == "conditional")
    assert ("lower_bound" in r) == (label in "IJ")
    if label in "MNP":
        assert "calculation" not in r
        continue
    calc = r["calculation"]
    assert calc["definition"] == r["method"] and calc["unit"] == "T" and calc["role"] == "difference"
    assert calc["bindings"]["/result"]["sha256"] == digest(claims["timing-origin", 1])
    a, b = map(coordinate, (decode(start), decode(stop)))
    assert [str(a), str(b) if b is not None else "unresolved"] == levels.replace("−", "-").split(", ")
    assert all(c["role"] == "level" for c in calc["conversions"])
    observed = {c["parameter"]: num(c["value"]) for c in calc["conversions"] if c["status"] == "known"}
    assert observed == ({"start": a} if b is None else {"start": a, "stop": b})
    if b is None:
        assert "value" not in calc and calc["gaps"]
        continue
    assert num(calc["value"]) == b - a
    if b >= a:
        assert num(r["lower_bound" if label in "IJ" else "value"]) == b - a
    else:
        assert r["reason"] == "reversed pair"

cases = result["cases"]
assert len(cases) == 6
for key, target in zip(("d1", "d2", "d3", "d4", "d5", "d6"), (740, F(9, 2), "invalid", 0, 7, "invalid")):
    r = cases[key]["result"]
    if target == "invalid":
        assert r["status"] == "invalid" and "value" not in r
    else:
        assert num(r["lower_bound" if key == "d5" else "value"]) == target
assert cases["d6"]["historical"]["predicted"] == "insufficient"
assert cases["d6"]["historical"]["match"] is False
assert cases["d6"]["result"]["checks"]["alignment"] == "violation"
assert "calculation" not in cases["d6"]["result"]

system = result["coordinates"]
probes = {}


def probe(label, expected, *, key="B", change=None, absent=(), wrong=None, lost_claim=False, pin_change=False):
    d = deepcopy(result["challenges"][key]["request"])
    initial = pin(d)
    if change:
        change(d)
    bank = {"clock": system, "observation": dict(start=d["start"], stop=d["stop"], endpoint=d["endpoint"],
                                                subject=key),
            "protocol": "synthetic elapsed table", "assessment": d["checks"]}
    support = {}
    for role, data in bank.items():
        ref = d["support"][role]
        ref["sha256"] = pin(data)
        if role not in absent:
            support[ref["id"], ref["revision"]] = encode(data) if role != wrong else b"other"
    try:
        answer = elapsed(reference, encode(d), initial if pin_change else pin(d), encode(system),
                         resolve_claim=lambda k, n: None if lost_claim and k == "timing-origin" else claims[k, n],
                         resolve_support=lambda k, n: support.get((k, n)))
    except (DataError, UnsupportedOperation) as exc:
        assert type(exc).__name__ == expected, (label, exc)
        answer = dict(rejected=expected, message=str(exc))
    else:
        assert answer["status"] == expected
        assert sorted(answer["missing"]) == sorted(absent)
        assert bool(answer["unresolved"]) == lost_claim
        assert all(k not in answer for k in ("lower_bound", "value", "calculation"))
    probes[label] = answer


for role in ("observation", "clock", "protocol", "assessment"):
    probe(role + "-absent", "insufficient", absent=[role])
    probe(role + "-wrong", "DataError", wrong=role)
probe("lost-origin", "insufficient", lost_claim=True)
probe("lost-with-violation", "insufficient", key="M", absent=["assessment"])
probe("unsupported", "unsupported-interpretation", change=lambda d: d["checks"].update(pairing="unsupported"),
      absent=["protocol"])
probe("censor-unknown", "insufficient", key="I", change=lambda d: d["checks"].update({"continued-risk": "unresolved"}))
probe("censor-violated", "invalid", key="I", change=lambda d: d["checks"].update({"continued-risk": "violation"}))
probe("censor-omitted", "DataError", key="I", change=lambda d: d["checks"].pop("continued-risk"))
probe("axis", "DataError", change=lambda d: d["time"].update(axis="amount"))
probe("profile", "UnsupportedOperation", change=lambda d: d.update(profile="unknown"))
probe("pin", "DataError", pin_change=True, change=lambda d: d.update(target="X"))
probe("bool", "DataError", change=lambda d: d["start"].update(value=True))
probe("target", "DataError", change=lambda d: d.update(target="wrong"))
print("table", len(table), "historical", len(cases), "report", pin(result))
print("probes", len(probes), pin(probes))
for label, record in probes.items():
    print(label, record.get("status", record.get("message")))
