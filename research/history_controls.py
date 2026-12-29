"""Independent historical scenarios, conditional calculations and synthetic host checks."""

from copy import deepcopy

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse
from measurement import change, history, reuse, temporal, units
from .limits_example import pin, q
from .scope_probe import fingerprint, probe, verified
from .series import replay

ORACLE = "d04d72782ab88010008fb7435bdc256b779134224298bedd3e66de9e00cf0005"
OPS = dict(S="sequence", I="interval", D="delta")
COMMON = ["measurement/exact.py", "measurement/expression.py", "schemas/domain/rational.schema.json"]
SEQUENCE = COMMON + ["measurement/history.py", "measurement/method.py", "measurement/units.py",
                     "docs/history.md", "schemas/domain/history.schema.json"]
FILES = dict(S=SEQUENCE,
             I=COMMON + ["measurement/temporal.py", "docs/time-support.md",
                         "schemas/domain/time-support.schema.json"],
             D=SEQUENCE + ["measurement/change.py", "measurement/reuse.py",
                           "measurement/proxy.py", "docs/change.md", "docs/reuse.md",
                           "schemas/domain/change.schema.json", "schemas/domain/reuse.schema.json",
                           "schemas/domain/reuse-rule.schema.json", "schemas/domain/unit-system.schema.json"])


def diamond(k):
    states = []
    for key, at, parents in [("r", 0, ""), ("a", 3, "r"), ("b", 2, "r"), ("c", 4, "ab")]:
        row = dict(id=key, at=q(at), parents={p: pin("rev-" + p) for p in parents},
                   revision=pin("rev-" + key), observation=pin("obs-" + key),
                   method=pin("method"), population=pin("population"))
        if parents:
            row.update(start=q(3 if key == "c" else 0), actor=pin("actor"), role="worker",
                       transition=pin("transition-" + key), interventions=[],
                       charges=["A" if key == "b" and k == "S8" else key.upper()])
        if key == "c" and k != "S5":
            row["reconciliation"] = pin("join")
        states.append(row)
    return dict(profile="measurement/history/99" if k == "S6" else history.PROFILE,
                subject=pin("subject"), clock=pin("clock"), states=states,
                baseline={"S2": "a", "S3": "b"}.get(k, "r"), end="a" if k == "S3" else "c")


def periods(k):
    basis = dict(clock="aligned", unit="s", period="0-to-9", scope="F", activity="active",
                 resource_kind="worker", identity_rule="same-token", effort_rule="equal",
                 coverage_evidence="fixture")
    events = [dict(event="x", resource="P", revision="1", start=q(0), end=q(4))]
    if k != "I4":
        events.append(dict(event="y", resource="P" if k == "I2" else "Q",
                           revision="1", start=q(2), end=q(6)))
    if k == "I2":
        events.append(dict(event="z", resource="P", revision="1", start=q(8), end=q(9)))
    if k in ("I3", "I8"):
        events.append(dict(events[0], end=q(5 if k == "I8" else 4)))
    if k == "I5":
        del events[1]["end"]
    return dict(profile="measurement/time-support/99" if k == "I6" else temporal.PROFILE,
                basis=basis, events=events, missing={"y": "end censored"} if k == "I4" else {})


def delta(k):
    h = diamond("S1")
    scope = dict(operation="delta", use="endpoint")
    rule = dict(**scope, id="comparison", revision=1,
                dimensions={a: dict(meaning=a, required=True, requires=[]) for a in reuse.CORE})
    left, right = [dict(history=fingerprint(h), state=a, observation=pin("obs-" + a)) for a in "rc"]
    assessment = dict(profile=reuse.PROFILE, **scope, left=left, right=right,
                      rule=dict(id="comparison", revision=1, sha256=fingerprint(rule)),
                      dimensions={a: dict(status="equal", reason="fixture", evidence=pin("match-" + a))
                                  for a in reuse.CORE})
    unit = dict(kind="length", dimension={"length": q(1)}, basis="local", origin="absolute")
    system = dict(profile=units.PROFILE, units=dict(m=unit), edges=[])
    base = dict(observation=left["observation"], projection=pin("projection"), value=q(7))
    end = dict(observation=right["observation"], projection=pin("projection"), value=q(7 if k == "D2" else 2))
    if k == "D4":
        del base["value"]
        base.update(status="unavailable", reason="lost reading")
    if k == "D5":
        del base["projection"]
    if k == "D8":
        end["projection"]["sha256"] = "1"*64
    body = dict(profile="measurement/endpoint-change/99" if k == "D6" else change.PROFILE,
                op="delta", assessment=fingerprint(assessment), use="endpoint",
                system=fingerprint(system), unit="m", scale="ratio", baseline=base, end=end,
                continuity=dict(status="break" if k == "D3" else "continuous", evidence=pin("continuity")))
    return dict(body=body, history=h, assessment=assessment, rule=rule, system=system)


def request(k):
    if k[0] == "S":
        doc = diamond(k)
        key = fingerprint(doc)
        return dict(target=key, records={} if k == "S4" else {key: doc})
    return periods(k) if k[0] == "I" else delta(k)


def sequence(raw):
    data = parse(raw)
    key = data["target"]
    if key not in data["records"]:
        return dict(status="insufficient-evidence", absent=key, stage="host")
    return history.trace(encode(data["records"][key]), key)


def difference(raw):
    data = parse(raw)
    return change.change(encode(data["body"]), fingerprint(data["body"]), encode(data["history"]),
                         encode(data["assessment"]), encode(data["rule"]), encode(data["system"]),
                         understood=set(reuse.CORE))


def interval(raw):
    return temporal.coverage(raw, digest(raw))


def replacement(f, case):
    if f == "S":
        return request("S2")
    other = deepcopy(case)
    if f == "I":
        other["basis"]["scope"] = "G"
    else:
        other["body"]["end"]["value"] = q(3)
    return other


def contract(f):
    return dict(operation=OPS[f], files=FILES[f],
                profile=dict(S=history.PROFILE, I=temporal.PROFILE, D=change.PROFILE)[f],
                output=dict(S="ancestry", I="coverage", D="end-minus-baseline")[f])


def execute(k, case):
    f = k[0]
    evaluate = dict(S=sequence, I=interval, D=difference)[f]
    if k.endswith("7"):
        return probe(contract(f), case, replacement(f, case), evaluate)
    try:
        return evaluate(encode(case))
    except (DataError, UnsupportedOperation) as error:
        return dict(error=type(error).__name__, detail=str(error))


ERRORS = {
    "S3": "/baseline: not an ancestor",
    "S5": ("/states/3: expected exactly id, revision, at, parents, observation, population, method, "
           "actor, role, transition, start, interventions, charges, reconciliation"),
    "S6": "/profile: unknown history",
    "S8": "/states/2: charge assigned to two transitions",
    "I5": "/events/1: expected exactly event, revision, resource, start, end",
    "I6": "/profile: unfamiliar time support profile",
    "I8": "/events/2: conflicting event identity",
    "D5": "/baseline: expected exactly observation, projection, value",
    "D6": "/profile: unfamiliar change profile",
    "D8": "/end: conflicting projection",
}


def ancestry(k, case):
    if k == "S4":
        return dict(status="insufficient-evidence", absent=fingerprint(diamond("S1")), stage="host")
    second = k == "S2"
    return dict(history=case["target"], baseline="a" if second else "r", end="c",
                inherited=list("ra" if second else "r"), added=list("bc" if second else "abc"),
                charges=list("BC" if second else "ABC"), joins=["c"], forks={"r": ["a", "b"]},
                observations={x: pin("obs-" + x) for x in "rabc"}, independence="unresolved",
                compatibility="unassessed", evidence_status="unverified")


def duration(k, case):
    p = [[q(0), q(4)]]
    both = [[q(0), q(6)]]
    pq = dict(P=dict(duration=q(4), support=p), Q=dict(duration=q(4), support=[[q(2), q(6)]]))
    if k == "I2":
        support = both + [[q(8), q(9)]]
        known = dict(occupied=q(7), span=q(9), effort=q(7), support=support,
                     resources=dict(P=dict(duration=q(7), support=support)))
    elif k == "I4":
        known = dict(occupied=q(4), span=q(4), effort=q(4), support=p, resources=dict(P=pq["P"]))
    else:
        known = dict(occupied=q(6), span=q(6), effort=q(8), support=both, resources=pq)
    return dict(record=fingerprint(case), basis=case["basis"], events={"I2": 3, "I4": 1}.get(k, 2),
                missing={"y": "end censored"} if k == "I4" else {},
                status="insufficient" if k == "I4" else "conditional", known=known)


def change_answer(k, case):
    a = case["assessment"]
    assessment = dict(assessment=fingerprint(a), operation="delta", use="endpoint",
                      left=a["left"], right=a["right"], rule=a["rule"], authority="conditional",
                      evidence_status="unverified", outcome="valid-comparison", matches=sorted(reuse.CORE),
                      bridges=[], differences=[], exclusions=[], gaps=[], unsupported=[], irrelevant=[])
    result = dict(request=fingerprint(case["body"]), assessment=assessment, operation="delta",
                  units=dict(difference="m"), direction="end-minus-baseline", shifts=[], gaps={},
                  evidence_status="unverified")
    if k == "D3":
        return dict(result, status="invalid-comparison")
    if k == "D4":
        return dict(result, status="insufficient-evidence",
                    gaps={"/baseline": dict(status="unavailable", reason="lost reading")})
    return dict(result, status="conditional", value=q(0 if k == "D2" else -5))


def matches(k, case, actual):
    if k in ERRORS:
        return actual == dict(error="UnsupportedOperation" if k.endswith("6") else "DataError",
                              detail=ERRORS[k])
    f = k[0]
    if k.endswith("7"):
        if not verified(contract(f), case, replacement(f, case), actual):
            return False
        actual = actual["calculation"]
    expected = dict(S=ancestry, I=duration, D=change_answer)[f](k, case)
    return encode(actual) == encode(expected)


def report():
    return replay("history", ORACLE, OPS, request, execute, matches)
