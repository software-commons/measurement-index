from commons_engine import digest, encode
from measurement.matched import ARMS, DESIGN, PROFILE, ROLES


def ref(key):
    return dict(id=key, revision=1, sha256=digest(encode({"id": key})))


def example():
    rows = {}
    for i in ("first", "second"):
        for arm in ARMS:
            key = i + "-" + arm
            units = dict.fromkeys(ROLES, "one")
            units.update(repeat=i, assignment=arm, observation=arm, inference=arm)
            rows[key] = dict(source=ref(key), units=units, arm=arm, pair=i,
                             controls={"task": i, "site": "north"})
    return dict(profile=PROFILE, design={k: ref(k) for k in DESIGN},
                controls={"task": ref("task-key"), "site": ref("site-key")}, rows=rows)
