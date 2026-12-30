"""Exercise the separately installed domain reader from a pinned review distribution."""

from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns
from zipfile import ZipFile

if __name__ == "__main__":
    # Only the two reviewed scripts and input archive are staged here.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import reader_limits as base
else:
    from . import reader_limits as base

DOMAIN = "00ff05123d77dd96d68a48959ac40bc8a1c0da86a6179a2ed3969df4e34ae2ed"
LIMITS = base.LIMITS | {"dense": (64, "axis count"), "outputs": (64, "axis count"),
                       "pair": (4096, "integer-bits"), "right": (4096, "integer-bits")}


def model(case, n, system):
    q = base.q
    ref = dict(id="fixture", revision=1, sha256="a"*64)
    inputs = {str(i): "s" for i in range(n if case == "dense" else 1 if case == "outputs" else 3)}
    outputs = {str(i): "s" for i in range(n)} if case in ("dense", "outputs") else {"r": "s"}

    def cell(value):
        return dict(units=["s", "s"], value=value)

    matrix = {i: {j: cell(q(2 if i == j else 1)) for j in inputs} for i in inputs}
    if case in ("pair", "right"):
        # The cross product is exactly 2^(n-1), though both reduced products fit.
        matrix["0"]["0"] = cell(q(1))
        if case == "pair":
            matrix["1"]["1"] = cell(q(1 << (n-3)))
            coupling = q(1, 2)
        else:
            matrix["1"]["1"] = cell(q((1 << 4096)-1, 1 << (n-4095)))
            coupling = q(1 << 2047)
        matrix["0"]["1"] = matrix["1"]["0"] = cell(coupling)
        matrix["2"]["2"] = dict(missing="absent")
    linear = {i: {j: cell(q(1)) for j in inputs} for i in outputs}
    return dict(profile="measurement/linear-covariance/1", inputs=inputs, outputs=outputs,
                system=base.pin(system), model_evidence=ref, covariance_evidence=ref,
                linear=linear, covariance=matrix)


def trial(case, n, system):
    if case in base.LIMITS:
        return base.trial(case, n, system)
    from commons_engine import encode, UnsupportedOperation
    from measurement.covariance import propagate

    limit, reason = LIMITS[case]
    doc = model(case, n, system)
    raw = encode(doc)
    identity = base.pin(raw)
    start, cpu = perf_counter_ns(), process_time_ns()
    try:
        result = propagate(raw, identity, system)
    except UnsupportedOperation as exc:
        location = {"dense": "/inputs: ", "outputs": "/outputs: "}.get(case, "")
        base.check(n > limit and str(exc) == location + reason, str(exc))
        result = dict(unsupported=str(exc))
    else:
        base.check(n <= limit, "limit did not raise")
    elapsed, used = perf_counter_ns()-start, process_time_ns()-cpu
    metadata = dict(model=identity, system=doc["system"], outputs=doc["outputs"],
                    evidence_status="unverified")
    if n <= limit and case in ("pair", "right"):
        base.check(result == dict(metadata, status="insufficient", gaps={"/covariance/2/2": "absent"}),
                   "lost incomplete state")
    elif n <= limit:
        keys = {str(i) for i in range(n)}
        expected = dict(units=["s", "s"], value=base.q(n*n + n if case == "dense" else 2))
        base.check(result == dict(metadata, status="conditional", gaps={}, covariance=result["covariance"])
                   and result["covariance"].keys() == keys
                   and all(row.keys() == keys and all(cell == expected for cell in row.values())
                           for row in result["covariance"].values()), "wrong propagated covariance")
    return dict(n=n, request=identity, size=len(raw), output=base.pin(encode(result)),
                error=result.get("unsupported"), elapsed_ns=elapsed, cpu_ns=used)


def run(root, data, case):
    import resource

    with ZipFile(BytesIO(data)) as archive:
        raw = archive.read("domain.zip")
    base.check(base.pin(raw) == DOMAIN, "different adapter")
    location = root / "domain.zip"
    location.write_bytes(raw)
    sys.path.insert(0, str(location))
    from commons_engine import encode
    unit = dict(kind="time", basis="clock", origin="absolute", dimension={"t": base.q(1)})
    system = encode(dict(profile="measurement/affine-units/1", units={"s": unit}, edges=[]))
    n = LIMITS[case][0]
    trials = [trial(case, k, system) for k in (n-1, n, n+1)]
    for name, module in tuple(sys.modules.items()):
        if name.split(".")[0] in {"measurement", "commons_engine"}:
            base.check(Path(module.__file__).is_relative_to(location), "different installation")
    return dict(trials=trials, case=case, python=sys.version, distribution=base.pin(data),
                library=DOMAIN, system=base.pin(system), approval=None,
                peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    base.check(sys.platform == "linux" and sys.flags.isolated and sys.flags.no_site
               and sys.dont_write_bytecode, "use isolated Linux Python -I -B -S")
    package, expected, case = sys.argv[1:]
    data = Path(package).read_bytes()
    base.check(base.pin(data) == expected, "different distribution")
    with TemporaryDirectory() as temp:
        print(json.dumps(run(Path(temp), data, case), sort_keys=True, separators=(",", ":")))
