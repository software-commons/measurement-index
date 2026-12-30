"""One isolated Linux process per reader limit. Supply a trusted distribution digest."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns
from zipfile import ZipFile

LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"
LIMITS = {"depth": (32, "expanded-depth"), "nodes": (4096, "expanded-nodes"),
          "bits": (4096, "integer-bits"), "steps": (1048576, "scalar-steps"),
          "axes": (64, "axis count"), "samples": (65536, "sample limit"),
          "token": (1024, "token-bytes")}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def pin(raw):
    return sha256(raw).hexdigest()


def q(n, d=1):
    return {"numerator": str(n), "denominator": str(d)}


def program(case, n):
    node = dict(type="boolean", literal=True)
    definitions = {}
    if case == "bits":
        node = dict(type="rational", literal=q(1 << (n-1)))
    elif case == "nodes":
        definitions["0"] = node
        for i in range(1, 11):
            ref = dict(dependency=str(i-1))
            definitions[str(i)] = dict(op="and", args=[ref, ref])
        node = dict(dependency="10")
    elif case == "token":
        key = "x" * n
        definitions[key] = node
        node = dict(dependency=key)
    if case in ("depth", "nodes"):
        for _ in range(n - (1 if case == "depth" else 4094)):
            node = dict(op="not", args=[node])
    return dict(profile="measurement/expression-scalar/1", definitions=definitions,
                parameters={}, result=node)


def request(case, n, system):
    ref = dict(id="fixture", revision=1, sha256="a"*64)
    if case == "axes":
        axes = {str(i): "s" for i in range(n)}
        grid = {i: {j: dict(units=["s", "s"], value=q(1)) for j in axes} for i in axes}
        return dict(profile="measurement/linear/1", op="matmul", system=pin(system), axes=axes,
                    inputs=axes, outputs=axes, left=grid, right=grid, evidence=ref)
    if case == "samples":
        values = {str(i): q(i*277 % 65536) for i in range(n)}
        return dict(profile="measurement/sample/1", eligible=list(values), closed=True, method=ref,
                    frame=ref, system=pin(system), unit="s", scale="ratio", grain="individual",
                    values=values, op="quantile", probability=q(1, 2), estimator="linear-end-knots")
    if case == "steps":
        return dict(charges=n)
    return program(case, n)


def trial(case, n, system):
    from commons_engine import encode, UnsupportedOperation
    from measurement import exact, expression, linear, sample

    limit, reason = LIMITS[case]
    raw = encode(request(case, n, system))
    identity = pin(raw)
    clock = perf_counter_ns()
    cpu = process_time_ns()
    try:
        if case == "axes":
            result = linear.calculate(raw, identity, system)
        elif case == "samples":
            result = sample.summarize(raw, identity, system)
        elif case == "steps":
            meter = exact.Arithmetic()
            for _ in range(n):
                meter.charge()
            result = dict(charges=meter.used)
        else:
            result = expression.evaluate(raw, b"{}")
    except UnsupportedOperation as error:
        check(n > limit and str(error).split(": ")[-1] == reason, str(error))
        if case == "steps":
            check(meter.used == limit, "charged overflow")
        result = dict(unsupported=str(error))
    elapsed, used = perf_counter_ns() - clock, process_time_ns() - cpu
    if n > limit:
        check("unsupported" in result, "limit not enforced")
    elif case == "axes":
        axes = {str(i) for i in range(n)}
        check(result["status"] == "conditional" and result["result"].keys() == axes and
              all(row.keys() == axes and all(cell == dict(units=["s", "s"], value=q(n))
                  for cell in row.values()) for row in result["result"].values()), "wrong matrix")
    elif case == "samples":
        check(result["status"] == "conditional" and result["value"] ==
              (q(32767) if n == 65535 else q(65535, 2)), "median")
    elif case == "steps":
        check(result["charges"] == n, "work meter")
    else:
        expected = q(1 << (n-1)) if case == "bits" else (case == "token" or
                   (n % 2 == (1 if case == "depth" else 0)))
        check(result["status"] == "known" and result["value"] == expected, "wrong expression")
        if case in ("depth", "nodes"):
            check(result["nodes"] == n, "node count")
    return dict(n=n, request=identity, size=len(raw), output=pin(encode(result)),
                error=result.get("unsupported"), elapsed_ns=elapsed, cpu_ns=used)


def run(root, data, case):
    import resource

    with ZipFile(BytesIO(data)) as archive:
        library = archive.read("library.zip")
        check(pin(library) == LIBRARY, "wrong library")
        lib = root / "library.zip"
        lib.write_bytes(library)
        path = root / "foundation.zip"
        path.write_bytes(archive.read("foundation.zip"))
        route = json.loads(archive.read("routing.json"))
        check(pin(path.read_bytes()) == route["archive"] and route["library"] == LIBRARY, "product drift")
    sys.path.insert(0, str(lib))
    clock = perf_counter_ns()
    from commons_engine import Engine, encode
    imported = perf_counter_ns()
    results = {}
    if case == "lookup":
        reader = Engine.open(path, sha256=route["knowledge"])
        loaded = perf_counter_ns()
        key = route["targets"]["duration"]
        response = reader.run("lookup", id=key)
        done = perf_counter_ns()
        check(response["status"] == "unqualified" and response["value"]["id"] == key, "wrong lookup")
        results.update(import_ns=imported-clock, validate_ns=loaded-imported,
                       lookup_ns=done-loaded, response=pin(encode(response)), key=key)
    else:
        unit = dict(kind="time", basis="clock", origin="absolute", dimension={"t": q(1)})
        system = encode(dict(profile="measurement/affine-units/1", units={"s": unit}, edges=[]))
        limit = LIMITS[case][0]
        results["trials"] = [trial(case, n, system) for n in (limit-1, limit, limit+1)]
        results["system"] = pin(system)
    for name, module in tuple(sys.modules.items()):
        if name.split(".")[0] in {"measurement", "commons_engine"}:
            check(Path(module.__file__).is_relative_to(lib), "unverified import")
    return dict(results, case=case, python=sys.version, distribution=pin(data), library=LIBRARY,
                peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, approval=None)


if __name__ == "__main__":
    check(sys.platform == "linux" and sys.flags.isolated and sys.flags.no_site
          and sys.dont_write_bytecode, "use isolated Linux Python -I -B -S")
    package, expected, case = sys.argv[1:]
    data = Path(package).read_bytes()
    check(pin(data) == expected, "wrong distribution")
    with TemporaryDirectory() as temp:
        print(json.dumps(run(Path(temp), data, case), sort_keys=True, separators=(",", ":")))
