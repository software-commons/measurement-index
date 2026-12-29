"""Compare independent readers on exact pre-seal inputs. No execution authority."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from commons_engine import DataError, digest, encode, parse
from measurement import dependency_operations as route, product
from . import dependency_example as lab

SCRIPT = "f0a1e885cbfab45eef89ee2e01023a2a6af685ce2e1d601e4246add5e3b4da1d"
ANSWER = "672d15305ad8f13a3c68255683d03285d4d5ff3434698d47d458fb0ab4f269b0"


def independent(args):
    script = Path(__file__).with_name("dependency-oracle.py")
    source, consumer = args["inputs"]
    if digest(script.read_bytes()) != SCRIPT:
        raise ValueError("changed independent reader")
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        (folder / "mi-candidate-third.zip").write_bytes(source.path.read_bytes())
        (folder / "lab-input.zip").write_bytes(consumer.path.read_bytes())
        (folder / "lab-plan.json").write_bytes(args["plan"])
        subprocess.run([sys.executable, "-I", "-B", str(script.resolve())],
                       cwd=folder, timeout=60, check=True)
        answer = (folder / "dependency-oracle.json").read_bytes()
    if digest(answer) != ANSWER:
        raise ValueError("different independent assessment")
    return parse(answer)


def details(view):
    absent, semantic, computation = set(), set(), set()
    for row in view["dependencies"]:
        address = row["record"]["lookup"]["identity"]["sha256"] + "/" + row["id"]
        semantic.update(digest(encode(p)) for p in row["missing"])
        for call in row["calls"].values() if "calls" in row else (row,):
            if not call["declared"]:
                absent.add(address)
            semantic.update(digest(encode(p)) for p in call["missing"])
            computation.update(digest(encode(p)) for p in call["unavailable"])
    return dict(status=view["capability"], undeclared=sorted(absent),
                missing_meanings=sorted(semantic), missing_computations=sorted(computation))


def compare(args):
    oracle = independent(args)
    legacy = product.inspect(args["inputs"], args["key"], args["operation"],
                             semantics=args["semantics"], computations=args["computations"])
    attempt = route.admit(**args)
    view = attempt["inspection"]
    rows = view["dependencies"]
    calls = {r["address"]: sorted(r["calls"]) for r in rows}
    links = sum(len(r["record"]["entry"]["links"]) for r in rows)
    if (calls != oracle["plan"]["calls"] or parse(args["plan"]) != oracle["plan"] or
            len(rows) != oracle["closure_records"] or links != oracle["closure_edges"] or
            attempt["outcome"] != "unauthorized" or oracle["authority"]["release"] or
            [p["identity"]["sha256"] for p in view["packages"]] != [p["digest"] for p in oracle["packages"]]):
        raise ValueError("different scope or authority")
    trials = dict(legacy=details(legacy), complete=details(view))
    for mode, missing in (("empty_meanings", ["semantics"]), ("empty_computations", ["computations"]),
                          ("both_missing", ["semantics", "computations"])):
        variant = dict(args, **{name: set() for name in missing})
        trial = route.admit(**variant)
        trials[mode] = details(trial["inspection"])
        if trial["outcome"] != trials[mode]["status"]:
            raise ValueError("different failure precedence")
    for mode in ("omission", "extra"):
        plan = parse(args["plan"])
        shared = lab.DOCUMENT + "/" + lab.DURATION
        replacement = [] if mode == "omission" else ["inspect", lab.ACTION]
        if replacement:
            plan["calls"][shared] = replacement
        else:
            del plan["calls"][shared]
        raw = encode(plan)
        try:
            route.inspect(args["inputs"], args["key"], args["operation"], plan=raw, expected=args["expected"])
        except DataError as error:
            if "different operation plan" not in str(error):
                raise
        else:
            raise ValueError("substituted plan accepted")
        try:
            result = route.inspect(args["inputs"], args["key"], args["operation"],
                                   plan=raw, expected=digest(raw), semantics=args["semantics"],
                                   computations=args["computations"])
        except DataError as error:
            if mode != "omission" or "precisely the dependency closure" not in str(error):
                raise
            capability = None
        else:
            capability = details(result)
        trials[mode] = dict(plan_sha256=digest(raw), exact_plan=False, target=shared,
                            operations=replacement, capability=capability)
    if encode(trials) != encode(oracle["cases"]):
        raise ValueError("different case outcomes")
    return dict(oracle=oracle, agreement=True, scope=attempt["scope_sha256"],
                issues=attempt["issues"], admission=attempt["admission"], approval=None)


if __name__ == "__main__":
    archive, = map(Path, sys.argv[1:])
    with TemporaryDirectory() as temp:
        report = compare(lab.request(archive, Path(temp)))
    sys.stdout.buffer.write(encode(report))
