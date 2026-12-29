"""Independently check the six finite reference projections on synthetic inputs only."""

from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
import json
from math import ceil
from pathlib import Path
import sys
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("assertions required")
sys.path.insert(0, str(Path.cwd()))
from commons_engine import DataError, UnsupportedOperation, VERSION
from measurement.finite import evaluate
from research.finite_checks import verify


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def pin(value):
    return digest(encode(value))


def num(x):
    return F(int(x["numerator"]), int(x["denominator"]))


assert VERSION == "1.1.1"
archive, ledger = map(Path, sys.argv[1:])
raw, log = archive.read_bytes(), ledger.read_bytes()
assert digest(raw) == "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
assert digest(log) == "e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba"
rows = json.loads(log)["rows"]
with ZipFile(BytesIO(raw)) as z:
    bodies = [json.loads(z.read(p)) for p in z.namelist() if p.startswith("measurement/records/")]
refs = {}
claims = {}
uses = 0
for body in bodies:
    slot = body["selector"]
    if body["kind"] != "reference" or slot == "ref/duration":
        continue
    assert pin(body) == rows[slot]["body"]
    ref = body["definition"].encode()
    doc = json.loads(ref)
    assert digest(ref) == body["sha256"] and slot == "ref/" + doc["id"]
    assert doc["id"] not in refs
    refs[doc["id"]] = ref
    for binding in doc["evidence"]:
        c = binding["claim"]
        source = Path("sces/records/claim/{}--{}.json".format(c["id"], c["revision"])).read_bytes()
        assert digest(source) == c["sha256"]
        claims[c["id"], c["revision"]] = source
        uses += 1
assert len(refs) == 6 and uses == 31

# Recalculate from raw case inputs before inspecting the returned value.
K, G, D, X, C = "conditional", "insufficient", "undefined", "reject", "conflict"
families = dict(c="eligible-count", p="proportion", e="exposure-rate", m="sample-mean",
                q="empirical-quantile", j="ordered-judgment")
expected_status = dict(c=[K,K,K,G,X], p=[K,K,D,X,G], e=[K,K,X,D,G],
                       m=[K,K,D,G,X], q=[K,K,K,K,D,G,X], j=[K,K,C,G,X])
result = verify(archive, ledger)
assert result["approval"] is None and result["synthetic"]
cases = result["cases"]
assert set(cases) == {k + str(i + 1) for k, states in expected_status.items() for i in range(len(states))}

for key, trial in sorted(cases.items()):
    group, i = key[0], int(key[1:]) - 1
    status = expected_status[group][i]
    ref = families[group]
    scope = rows["ref/" + ref]
    d, request, answer = trial["original"], trial["request"], trial["result"]
    assert trial["scope"] == scope["scope"] and pin(d) == scope["cases"][key]["request"]
    assert request["reference"] == ref and request["definition"] == digest(refs[ref])
    if status == X:
        assert list(answer) == ["rejection"]
    else:
        assert answer["authority"] == "conditional" and answer["request"] == pin(request)
        assert answer["status"] == status and answer["checks"] == request["checks"]
        assert not answer["missing"] and not answer["unresolved"]
        detail = answer["result"]
        assert detail["status"] == status and ("value" in detail) == (status == K)

    if group in "cp":
        frame = set(d["opportunities"])
        denominator = set(d["sets"][0]["included"])
        if group == "c":
            if status == X:
                assert denominator - frame
                continue
            assert set(detail["members"]["included"]) == denominator & frame
            assert detail["listed"] == len(denominator)
            if status == K:
                assert num(detail["value"]) == len(frame & denominator)
            else:
                assert not d["closure"]["closed"]
        else:
            numerator = set(d["sets"][2]["included"])
            if status == X:
                assert numerator - denominator
                continue
            assert detail["included_counts"] == [len(numerator), len(denominator)]
            if status == G:
                assert detail["pending_count"] == len(d["sets"][2]["pending"]) == 1
            elif status == D:
                assert not denominator
            else:
                assert numerator <= denominator <= frame
                assert num(detail["value"]) == F(len(numerator), len(denominator))
    elif group == "e":
        support = {}
        total = F(0)
        for person, info in d["subjects"].items():
            spans = [(num(w["start"]), num(w["end"])) for w in info["intervals"]]
            support[person] = spans
            cuts = sorted({x for span in spans for x in span})
            total += sum(b-a for a, b in zip(cuts, cuts[1:]) if any(x <= a < y for x, y in spans))
        supported = [any(x <= num(e["time"]) < y for x, y in support[e["subject"]]) for e in d["events"]]
        if status == X:
            assert not all(supported)
            continue
        count = len({e["id"] for e in d["events"]})
        assert all(supported) and detail["supported_count"] == count and num(detail["known_exposure"]) == total
        if status == K:
            assert num(detail["value"]) == F(count, 1) / total
        elif status == D:
            assert not total and not count
        else:
            assert d["capture_gap"]
    elif group in "mq":
        inp = d["request"]
        ids = inp["eligible"]
        vals = sorted((num(value), k) for k, value in inp["values"].items())
        if status == X:
            assert len(ids) != len(set(ids)) or num(inp["probability"]) > 1
        elif status == D:
            assert not ids
        elif status == G:
            assert set(detail["gaps"]) == {"/values/" + k for k in set(ids) - set(inp["values"])}
            assert all(g["status"] == "unobserved" for g in detail["gaps"].values())
        elif group == "m":
            assert num(detail["value"]) == sum(x for x, k in vals) / len(ids)
        else:
            rank = max(1, ceil(num(inp["probability"]) * len(ids)))
            v, k = vals[rank - 1]
            assert num(detail["value"]) == v and detail["contributors"] == [k, k]
            assert detail["ranks"] == [rank, rank] and num(detail["upper_weight"]) == 0
    else:
        row = d["request"]["left"]
        ratings = row["ratings"]
        codes = d["manual"]["categories"]
        if status == X:
            assert set(ratings.values()) - set(codes)
            continue
        assert detail["positions"] == {k: codes.index(v) for k, v in ratings.items()}
        assert detail["ratings"] == ratings and detail["conflict"] == (len(set(ratings.values())) > 1)
        assert set(detail["gaps"]) == set(row["panel"]) - set(ratings)
        assert all(g["status"] == "unobserved" for g in detail["gaps"].values())
        if status == K:
            assert not detail["gaps"] and set(ratings.values()) == {detail["value"]}


probes = {}


def probe(key, label, expect, *, change=None, missing=None, tamper=None, stale=False, no_claims=False):
    assert label not in probes
    d = deepcopy(cases[key]["request"])
    original = pin(d)
    if change:
        change(d["input"], d["checks"])
    record = dict(synthetic=key, definition=d["definition"], input=pin(d["input"]))
    d["assessment"]["sha256"] = pin(record)

    def support(identifier, revision):
        assert revision == 1
        if identifier == missing:
            return None
        if identifier == tamper:
            return b"wrong"
        return encode(record if identifier == d["assessment"]["id"] else {"key": identifier})

    try:
        out = evaluate(refs[d["reference"]], encode(d), original if stale else pin(d),
                       resolve_claim=lambda k, rev: None if no_claims else claims[k, rev],
                       resolve_support=support)
    except (DataError, UnsupportedOperation) as error:
        assert expect == type(error).__name__, (label, error)
        out = dict(rejection=expect, message=str(error))
    else:
        assert out["status"] == expect, (label, out)
        assert ("value" in out.get("result", {})) == (expect == K)
        if missing or no_claims:
            assert "result" not in out and (out["missing"] or out["unresolved"])
    probes[label] = out
    return out.get("result", {})


bad = "DataError"
for group in families:
    code = group + "1"
    probe(code, code + "-absent", G, missing="synthetic/" + code)
    probe(code, code + "-tamper", bad, tamper="synthetic/" + code)
    probe(code, code + "-unknown", G, change=lambda x, c: c.update(identity="unresolved"))
    probe(code, code + "-violation", "invalid", change=lambda x, c: c.update(identity="violation"))
    probe(code, code + "-unsupported", "unsupported-interpretation", change=lambda x, c: c.update(identity="unsupported"))
    probe(code, code + "-claims", G, no_claims=True)
    probe(code, code + "-stale", bad, stale=True, change=lambda x, c: c.update(identity="violation"))

probe("j1", "wrong-rubric", bad, change=lambda x, c: x["manual"].update(language="other"))
probe("j1", "wrong-use", G, change=lambda x, c: x.update(use="other"))
probe("j1", "lost-training", G, missing="usability-training")
probe("j1", "duplicate-rater", bad, change=lambda x, c: x["row"]["panel"].update(C=x["row"]["panel"]["A"]))
probe("j1", "administration", G, change=lambda x, c: x["row"].update(administration=x["row"]["population"]))
conflict = probe("j3", "dispute", C, change=lambda x, c: x["row"]["ratings"].update(
    C=dict(status="unavailable", reason="no record")))
assert conflict["conflict"] and conflict["gaps"]["C"]["status"] == "unavailable"
probe("q1", "alternate-rule", bad, change=lambda x, c: x["request"].update(estimator="jump-average"))
probe("q1", "ordinal", bad, change=lambda x, c: x["request"].update(scale="ordinal-code"))
probe("m1", "aggregate", bad, change=lambda x, c: x["request"].update(grain="group-mean"))
probe("m1", "stale-system", bad, change=lambda x, c: x["system"]["units"]["s"].update(basis="other"))
probe("m1", "missing-method", G, missing="summary")
rank = probe("q1", "swapped-order", K, change=lambda x, c: x["request"]["eligible"].reverse())
assert rank["contributors"] == ["c", "c"] and num(rank["value"]) == 3
probe("c1", "missing-selector", bad, change=lambda x, c: x.update(select="absent"))
probe("p1", "open-frame", G, change=lambda x, c: x["population"]["closure"].update(closed=False))
probe("p1", "wrong-share", bad, change=lambda x, c: x.update(select="included"))
probe("c1", "bad-partition", bad, change=lambda x, c: x["population"]["sets"][0]["pending"].append("a"))
rate = probe("e1", "repeated-event", K, change=lambda x, c: x["events"].append(x["events"][0]))
assert rate["supported_count"] == 3 and num(rate["value"]) == F(3, 4)
probe("e2", "collision", bad, change=lambda x, c: x["events"][0].update(id="B"))
probe("e1", "wrong-exposure", bad, change=lambda x, c: x["exposure"].update(numerator="5"))
probe("e1", "missing-clock", G, missing="service-clock")


def reverse_fields(x):
    if type(x) is list:
        return [reverse_fields(v) for v in x]
    if type(x) is dict:
        return {k: reverse_fields(v) for k, v in reversed(list(x.items()))}
    return x


for group, family in families.items():
    key = group + "1"
    data = cases[key]["request"]
    original = pin(data)
    answers = []
    for packet in (data, reverse_fields(data)):
        assert pin(packet) == original
        calls = []
        answer = evaluate(refs[family], json.dumps(packet).encode(), original,
                          resolve_claim=lambda k, n: claims[k, n],
                          resolve_support=lambda k, n: calls.append((k, n)))
        assert answer["status"] == G and "result" not in answer
        assert calls == sorted(set(calls))
        assert calls == [(item["id"], item["revision"]) for item in answer["missing"]]
        assert ("synthetic/" + key, 1) in calls
        if key == "j1":
            assert all((k, 1) in calls for k in ("A", "B", "C"))
        answers.append(answer)
    assert encode(answers[0]) == encode(answers[1])
    probes[key + "-reordered"] = answers[0]

probe("j1", "conflicting-digests", bad, change=lambda x, c: x["row"]["administration"].update(sha256="0"*64))
print("cases", len(cases), "uses", uses, "report", pin(result))
print("probes", len(probes), pin(probes))
