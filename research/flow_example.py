"""Synthetic opportunity flow with non-nested validity and success."""

from commons_engine import digest, encode
from measurement.flow import PROFILE
from measurement.population import PROFILE as FRAME, ROLES
from research.limits_example import pin


def example():
    ids = "abcdefgh"
    frame = dict(profile=FRAME, frame="planned", closure=dict(closed=True, basis="roster"),
                 opportunities={k: {role: k for role in ROLES} for k in ids},
                 observations={}, sets=[], proportions={})
    stages = []
    for key, members, reason in (
            ("eligible", "abcdefg", "outside scope"),
            ("enrolled", "abcdef", "not enrolled"),
            ("attempted", "abcde", "no attempt"),
            ("completed", "abcd", "no completion"),
            ("successful", "abc", "no success"),
            ("valid", "abde", "no valid record"),
            ("accepted", "ab", "no validated success"),
            ("reported", "a", "not reported")):
        rule = "rule-" + key
        frame["sets"].append(dict(id=key, op="predicate", rule=rule, included=list(members),
                                  excluded=[k for k in ids if k not in members], pending=[]))
        stages.append(dict(set=key, rule=pin(rule),
                           reasons={k: key if k in members else reason for k in ids}))
    for denom in ("universe", "attempted", "successful", "valid"):
        frame["proportions"][denom] = dict(numerator="accepted", denominator=denom,
                                          estimand="accepted-per-" + denom)
    return dict(profile=PROFILE, population=digest(encode(frame)), evidence=pin("log"),
                stages=stages), frame
