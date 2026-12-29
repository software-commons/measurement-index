"""Finite pre-seal challenges. Use the same synthetic fixture builders in both runs."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


def exercise():
    from commons_engine import DataError, digest, encode
    from measurement.exact import Arithmetic, render
    from tests import test_accounting as cost, test_experimental_units as units
    from tests import test_historical as past, test_history as history, test_pareto as pareto
    from tests import test_population as population, test_reuse as reuse, test_scales as scales
    from tests import test_specialist as method, test_temporal as time, test_units as axis

    results = {}

    def compare(key, expected, observed, full):
        if key in results or encode(expected) != encode(observed):
            raise ValueError(f"{key}: expected {expected}, observed {observed}")
        results[key] = dict(expected=expected, observed=observed, report=digest(encode(full)))

    q = axis.q
    overlap = time.check(time.example(time.event("a", 0, 6), time.event("b", 4, 10, "B")))
    compare("overlap", [q(10), q(12)], [overlap["known"][k] for k in ("occupied", "effort")], overlap)

    subtotal = cost.run(dict(cost.example(), parts=["both"]))
    try:
        cost.run(dict(cost.example(), parts=["a", "a1"]))
    except DataError as exc:
        refusal = str(exc)
    else:
        raise ValueError("accepted repeated charge")
    compare("hierarchy", [q(15), True], [subtotal["total"], "duplicate coverage" in refusal],
            [subtotal, refusal])

    quantity = axis.item("novel", "example", "shifted", {"private-axis": q(1)})
    system = axis.graph({"a": quantity, "b": quantity}, axis.edge("a", "b", q(3), q(5)))
    level = system.convert(q(2), "a", "b", "level")
    difference = system.convert(q(2), "a", "b", "difference")
    back = system.convert(level["value"], "b", "a", "level")
    compare("new-dimension", q(2), back["value"], back)
    compare("offset", [q(11), q(6)], [level["value"], difference["value"]], [level, difference])

    experiment = units.example()
    for key, row in experiment["rows"].items():
        row["units"].update(replication=row["pair"], observation=key)
    groups = units.read(experiment)
    compare("repeated", [4, 1, None, None],
            [len(groups["groups"]["observation"]), len(groups["groups"]["cluster"]),
             groups["effective_sample_size"], groups["comparison"]["independent_replications"]], groups)
    lineage = history.check(dict(history.history(), baseline="d"))
    compare("inheritance", [list("abd"), ["charge-c", "charge-e"]],
            [lineage["inherited"], lineage["charges"]], lineage)

    frame = population.frame()
    frame["sets"][0].update(included=["b"], pending=["a"])
    result = population.check(frame)
    ratio = result["proportions"]["attempt"]
    compare("partial", ["insufficient", False], [ratio["status"], "value" in ratio], result)

    pair = past.Historical()
    pair.setUp()
    pair.right["states"][0]["method"] = reuse.ref("new-method")
    pair.dims["method"] = past.decision("different")
    change = pair.run_pair(pair.support())
    compare("method", "invalid-comparison", change["outcome"], change)

    maps = [scales.check(scales.finite("ordinal", labels)) for labels in ("ABC", "CBA")]
    compare("ordinal", [True, False], [r["admissible"] for r in maps], maps)
    squared = render(Arithmetic().apply("power", Fraction(-3, 5), Fraction(2)))
    compare("nonlinear", q(9, 25), squared, squared)
    vector = pareto.check(pareto.example())
    compare("objectives", [["a", "b"], "trade-off", False],
            [vector["frontier"], vector["pairs"][0]["result"], "score" in vector], vector)
    descriptor = method.check(dict(method.example(), operation="fit"))
    compare("unsupported", ["conditional-description", "unsupported-computation", False],
            [descriptor["interpretation"], descriptor["computation"], "value" in descriptor], descriptor)
    if len(results) != 12:
        raise ValueError("incomplete challenges")
    return encode(dict(results=results, synthetic=True, approval=None))


def run(reader, mode):
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("use -I -B -S")
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as directory:
        data = reader.read_bytes()
        if sha256(data).hexdigest() != "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec":
            raise ValueError("different reader")
        kit = Path(directory).resolve() / "reader.zip"
        kit.write_bytes(data)
        if mode not in ("source", "kit"):
            raise ValueError("expected source or kit")
        sys.path.extend(map(str, (kit, root) if mode == "kit" else (root, kit)))
        result = exercise()
        for name, module in list(sys.modules.items()):
            family = name.split(".")[0]
            if family in ("measurement", "commons_engine"):
                origin = root if family == "measurement" and mode == "source" else kit
                if not Path(module.__file__).is_relative_to(origin / family):
                    raise ValueError("unexpected import " + name)
        sys.stdout.buffer.write(result)


if __name__ == "__main__":
    reader, mode = sys.argv[1:]
    run(Path(reader), mode)
