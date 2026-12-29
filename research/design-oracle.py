"""Independent synthetic quantile challenges. Run from the project root with -I -B."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("requires enabled assertions")
sys.path.insert(0, str(Path.cwd()))
from commons_engine import DataError, VERSION
from measurement import design

ADAPTER = "b90f2fae84c094506cef3d257bdc8417bdbbb951e7319500600a59db6ae64a82"
ARCHIVE = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
BODY = "ba6a1a54573d502cca9543e100db778b044b8e2f28ae8d1ae31eb8ca09c5e3eb"
RULE = "ff53c3e780c9bfc0f0f38ee19e2ebd61da7b28ce51527b357be7333c60fbe862"
DEFINITION = "8320160289fea4a3ec1e1595eb88c07cdee7c195878d1356121f72f131990425"
AXES = "population sampling inclusion probability rank endpoints ties".split()
USE = "strict-design/empirical-quantile/" + DEFINITION
KNOWN = {USE + "/" + key for key in AXES}


def encode(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def pin(x):
    return sha256(encode(x)).hexdigest()


def ref(label):
    return dict(id="demo/" + label, revision=1, sha256=pin(label))


raw = Path(sys.argv[1]).read_bytes()
assert VERSION == "1.1.1" and sha256(raw).hexdigest() == ARCHIVE
assert sha256(Path(design.__file__).read_bytes()).hexdigest() == ADAPTER
with ZipFile(BytesIO(raw)) as z:
    body, = [item for p in z.namelist() if p.startswith("measurement/records/")
             and (item := json.loads(z.read(p)))["selector"] == "ref/empirical-quantile"]
assert pin(body) == BODY and body["design"]["sha256"] == RULE and body["sha256"] == DEFINITION

base = dict(profile="measurement/reference-design/1", body=BODY, design=RULE,
            pair=dict(left=ref("a"), right=ref("b")), evidence=ref("audit"),
            admission=dict(left="established", right="established", alignment="established"),
            findings=dict.fromkeys(AXES, "agreed"))
owners = dict(left="a", right="b", evidence="audit")
gap = dict(status="conflicting", reason="two rank conventions")
A, D, G, U = "valid-comparison", "invalid-comparison", "insufficient-evidence", "unsupported-interpretation"
records = {}


def test(label, expect, *, admissions=None, findings=None, unknown=False, absent=(), overrides=None,
         mutate=None, original_pin=False, reference=body):
    data = deepcopy(base)
    data["admission"].update(admissions or {})
    data["findings"].update(findings or {})
    if mutate:
        mutate(data)
    calls = []
    bank = {("demo/" + name, 1): encode(name) for name in owners.values()}
    for role in absent:
        bank["demo/" + owners[role], 1] = None
    for role, value in (overrides or {}).items():
        bank["demo/" + owners[role], 1] = value

    def resolve(key, revision):
        calls.append((key, revision))
        return bank[key, revision]

    meanings = KNOWN - ({USE + "/probability"} if unknown else set())
    try:
        result = design.assess(encode(reference), encode(data), expected_body=BODY, resolve=resolve,
                               expected_assessment=pin(base if original_pin else data), understood=meanings)
    except DataError as exc:
        assert expect.startswith("reject ") and str(exc).startswith(expect[7:]), (label, exc)
        result = dict(rejection=str(exc))
    else:
        assert result["outcome"] == expect and result["authority"] == "conditional", label
        assert sorted(calls) == sorted(bank) and result["missing"] == sorted(absent), label
        assert result["assessment"] == pin(data) and result["definition"] == DEFINITION
        assert all(result[k] == data[k] for k in ("pair", "admission", "evidence", "body"))
        trace = result["design"]
        assert trace["rule"] == RULE and trace["use"] == USE and "outcome" not in trace
        assert trace["gaps"] == ([dict(gap, condition="rank", side=s) for s in ("left", "right")]
                                 if data["findings"]["rank"] == gap else [])
        assert trace["exclusions"] == sorted(k for k, v in data["findings"].items() if v == "different")
        assert [x["condition"] for x in trace["unsupported"]] == (["probability"] if unknown else [])
    assert label not in records
    records[label] = result


test("complete", A)
test("cost-versus-duration", D, admissions=dict(alignment="violation"))
test("unverified-alignment", G, admissions=dict(alignment="unresolved"))
test("two-failures", D, admissions=dict(left="violation", right="violation"))
test("uncertain-with-difference", D, admissions=dict(left="unresolved"), findings=dict(rank="different"))
test("uncertain-with-conflict", G, admissions=dict(right="unresolved"), findings=dict(rank=gap))
test("conflict", G, findings=dict(rank=gap))
mixed = dict(rank=gap, ties="different")
test("host-unsupported", U, admissions=dict(right="unsupported", left="violation"), findings=mixed)
test("axis-unsupported", U, unknown=True, admissions=dict(alignment="violation"), findings=mixed)
test("known-difference", D, findings=mixed)
for role in owners:
    test("missing-" + role, G, absent=[role])
    test("wrong-" + role, "reject /" + role + ": different supporting bytes", overrides={role: b"other"})
test("all-missing", G, absent=tuple(owners))
test("unavailable-difference", G, absent=["evidence"], findings=mixed, admissions=dict(left="violation"))
test("unavailable-unsupported", U, absent=["right"], unknown=True, findings=mixed)
test("unavailable-and-substituted", "reject /right:", absent=["left"], overrides=dict(right=b"wrong"))
test("empty-bytes", "reject /evidence:", overrides=dict(evidence=b""))
test("wrong-type", "reject /evidence:", overrides=dict(evidence=bytearray(encode("audit"))))
test("false-digest", "reject /evidence:", mutate=lambda x: x["evidence"].update(sha256="0" * 64))
test("unresolved-false-digest", G, absent=["evidence"], mutate=lambda x: x["evidence"].update(sha256="0" * 64))
test("swapped", "reject /assessment:", original_pin=True,
     mutate=lambda x: x["pair"].update(left=ref("b"), right=ref("a")))
test("prior", "reject /body:", mutate=lambda x: x.update(design=body["prior"]["design"]))
test("omission", "reject : expected exactly", mutate=lambda x: x.pop("evidence"))
test("tamper", "reject /reference:", reference=dict(body, state="changed"))
test("collision", "reject /pins:", mutate=lambda x: x["evidence"].update(id="demo/a"))
test("omitted-axis", "reject /findings:", mutate=lambda x: x["findings"].pop("ties"))
test("opaque", "reject /findings/rank:", mutate=lambda x: x["findings"].update(rank="failed"))
test("malformed", "reject /evidence:", mutate=lambda x: x["evidence"].update(sha256="x"))
print(len(records), pin(records))
for key, result in records.items():
    print(key, result.get("outcome", result.get("rejection")))
