"""Offline loom fixture. Only the pinned library joins the import path."""
import sys

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site):
    raise RuntimeError("Run with -I -B -S and without optimization")

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def digest(raw):
    return sha256(raw).hexdigest()


library, foundation = map(Path, sys.argv[1:])
if library.samefile(foundation):
    raise ValueError("Expected distinct library and foundation archives")
pins = {
    library: "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772",
    foundation: "a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87",
}


def verify():
    for path, expected in pins.items():
        if digest(path.read_bytes()) != expected:
            raise ValueError(path)


verify()
sys.path.insert(0, str(library.resolve()))
from commons_engine import DataError, Engine, parse, discover, encode, package_bytes
from measurement.product import Input, inspect
from measurement.method import derive
from measurement.quantity_access import reviewed_derive

OWNER = "fictional/loom"
DATA = "loom-sampler"
ED = "1.0.0"
BASIS = "36b65afa3e0b4413b04f07f0205c67ac"
TARGET = "ac6ce82ccc5041a7aa19ef70b94b930b"
COMMON = "measurement/product/1"
BASE = dict(dataset="measurement-index", edition="1.0.0-rehearsal.4",
            owner="software-commons/measurement-index",
            digest="193a77eb28c8aec7dd0461bbf7d5ae2c52659a26b9d427a0f3538a6438167648")
REF = ["stipulation"]


def pin(name, raw):
    return dict(id=OWNER + "/" + name, revision=1, sha256=digest(raw))


def rat(n, d=1):
    return dict(numerator=str(n), denominator=str(d))


unit = dict(kind="weft-count", basis="draft-a", dimension={"weft": rat(1)}, origin="absolute")
system = dict(profile="measurement/affine-units/1", units=dict(pick=unit, repeat=unit),
              edges=[{"from": "repeat", "to": "pick", "factor": rat(7), "offset": rat(0)}])
claim = pin("stipulation", b"Subtract the reserved picks from the plan in repeats of seven picks.")
method = dict(
    profile="measurement/quantity-method/1", system=digest(encode(system)),
    types=dict(balance=dict(role="difference", unit="repeat")),
    parameters=dict(plan=dict(type="balance", source="repeat"),
                    reserve=dict(type="balance", source="pick")),
    program=dict(profile="measurement/expression-scalar/1",
                 parameters=dict(plan="rational", reserve="rational"), definitions={},
                 result=dict(op="subtract", args=[dict(parameter="plan"), dict(parameter="reserve")])),
    rules={"/result": dict(output="balance", evidence=claim)}, output="balance")
raw = encode(dict(plan=dict(type="balance", unit="repeat", value=rat(5)),
                  reserve=dict(type="balance", unit="pick", value=rat(9))))
with ZipFile(library) as archive:
    schemas = [pin(n, archive.read("schemas/domain/" + n + ".schema.json"))
               for n in ("unit-system", "quantity-method")]
reader = pin("reader", library.read_bytes())
semantics = [digest(encode(v)) for v in schemas + [claim]]
computations = [digest(encode(reader))]


def publish(unit_kind="units"):
    profile = dict(profile=COMMON, projection="identity-only", owner=OWNER,
                   namespaces=["loom"], foundation=BASE,
                   limits=dict(depth=32, edges=4096, records=4096), records={})
    rows, files = [], {}
    for key, body, schema, kind in [(BASIS, system, schemas[0], unit_kind),
                                    (TARGET, method, schemas[1], "formula")]:
        files[f"measurement/records/{key}.json"] = encode(body)
        facts = dict(namespace="loom", kind=kind, revision=1, body_sha256=digest(encode(body)))
        edge = dict(role="basis", id=BASIS, kind=unit_kind, namespace="loom",
                    revision=1, dependency=True, external=None)
        profile["records"][key] = dict(
            namespace="loom", kind=kind, revision=1, schema=schema, rule=claim,
            links=[edge] if key == TARGET else [],
            operations=dict(derive=dict(required=[claim], optional=[], computation=[reader])),
            evidence={k: {"stipulation": "1"} for k in body})
        rows.append(dict(id=key, aliases=[], evidence=REF, label="Draft A " + kind,
                         facts={k: dict(value=v, evidence=REF) for k, v in facts.items()},
                         links=[dict(relation="basis", id=BASIS, evidence=REF)] if key == TARGET else []))
    files["measurement/profile.json"] = encode(profile)
    lookup = dict(kind="get", evidence=REF, explanation="Retrieve a draft identity.")
    doc = dict(contract="software-commons/1.0", dataset=DATA, edition=ED,
               source=digest(Path(__file__).read_bytes()), requires=["get"], records=rows,
               schema=dict(id=COMMON, edition=ED, fields=dict(namespace="string", kind="string",
                                                            revision="integer", body_sha256="string")),
               evidence=dict(stipulation=dict(locator=claim["id"], revision="1", status="provisional")),
               rules=dict(edition=ED, operations=dict(lookup=lookup)),
               coverage=dict(scope="Synthetic loom draft.", limitations=["No evidence."],
                             exclusions={k: "Only lookup." for k in
                                         "compare dependencies filter rule search traverse compose rank".split()}),
               attachments={k: digest(v) for k, v in files.items()})
    return package_bytes(doc, files), digest(encode(doc))


with TemporaryDirectory() as directory:
    path = Path(directory) / "loom.zip"
    data, knowledge = publish()
    path.write_bytes(data)
    local = Engine.open(path, sha256=knowledge)
    description = local.describe()
    assert description["operations"]["lookup"]["kind"] == "get"
    assert description["sha256"] == knowledge and description["approval"] is None
    entry = local.run("lookup", id=TARGET)
    assert entry["status"] == "unqualified"
    assert entry["value"]["links"][0]["id"] == BASIS
    assert discover([foundation, path], dataset=DATA, edition=ED, approvals={}) == {}
    print(DATA, ED, knowledge, "lookup unqualified, approved discovery empty")
    inputs = [Input(foundation, BASE["digest"], BASE["owner"],
                    ("operation", "reference", "specification", "theory")),
              Input(path, knowledge, OWNER, ("loom",))]
    caps = dict(semantics=semantics, computations=computations)
    report = inspect(inputs, TARGET, "derive", **caps)
    assert report["capability"] == "features-present"
    assert report["projection"] == "identity-only"
    assert [p["owner"] for p in report["packages"]] == [BASE["owner"], OWNER]
    dependencies = report["dependencies"]
    assert [(r["owner"], r["id"]) for r in dependencies] == [(OWNER, BASIS), (OWNER, TARGET)]
    basis, formula = [r["record"] for r in dependencies]
    assert all(r["lookup"]["status"] == "unqualified" for r in [basis, formula])
    assert formula["entry"]["links"] == [
        dict(role="basis", id=BASIS, kind="units", namespace="loom",
             revision=1, dependency=True, external=None)]
    method_bytes = encode(formula["body"])
    unit_bytes = encode(basis["body"])
    expected = digest(encode(method))
    assert digest(method_bytes) == entry["value"]["facts"]["body_sha256"]["value"] == expected
    assert digest(unit_bytes) == method["system"]
    print("features-present, units then formula, both unqualified")

    # Separate synthetic arithmetic check. No reviewed result is requested from derive.
    result = derive(method_bytes, expected, unit_bytes, raw)
    oracle = Fraction(5 * 7 - 9, 7)
    assert result["value"] == rat(oracle.numerator, oracle.denominator)
    assert result["status"] == "known" and result["unit"] == "repeat"
    assert result["role"] == "difference" and result["output"] == "balance"
    assert result["conversions"][1]["factor"] == rat(1, 7)
    assert result["authority"] == "conditional" and result["evidence_status"] == "unverified"
    assert result["bindings"] == {"/result": claim}
    print("conditional unverified balance", oracle, "repeats")
    invalid = parse(raw)
    invalid["reserve"]["unit"] = "repeat"
    try:
        derive(method_bytes, expected, unit_bytes, encode(invalid))
    except DataError as error:
        print("source mismatch rejected", str(error))
    else:
        raise AssertionError("Expected source-unit rejection")

    for meanings, algorithms, outcome in [
        ([], computations, "unsupported-interpretation"),
        (semantics, [], "unsupported-computation"),
        (semantics, computations, "unauthorized"),
    ]:
        review = reviewed_derive(inputs, TARGET, raw, use="dry-run", reader=reader,
                                 semantics=meanings, computations=algorithms)
        assert review["outcome"] == outcome and review["admission"] == "withheld"
        assert review["decision"] is None and "result" not in review and "value" not in review
        print("withheld", outcome)
    assert review["inspection"]["capability"] == "features-present"
    assert {i["document"] for i in review["issues"] if i["reason"] == "no-receipt"} == {
        BASE["digest"], knowledge}
    assert any(i["reason"] == "no-trusted-decision" for i in review["issues"])
    # Isolate this alternative from the original edition's input set.
    alternative = Path(directory) / "variant.zip"
    variant, alternate_digest = publish("unit-system")
    alternative.write_bytes(variant)
    other = [inputs[0], Input(alternative, alternate_digest, OWNER, ("loom",))]
    structural = inspect(other, TARGET, "derive", **caps)
    assert structural["capability"] == "features-present"
    basis_row, formula_row = structural["dependencies"]
    assert basis_row["record"]["entry"]["kind"] == "unit-system"
    assert formula_row["record"]["entry"]["links"][0]["kind"] == "unit-system"
    unsupported = reviewed_derive(other, TARGET, raw, use="dry-run", reader=reader, **caps)
    assert unsupported["admission"] == "withheld"
    assert unsupported["outcome"] == "unsupported-interpretation"
    assert "result" not in unsupported and "value" not in unsupported
    print("unit-system variant features-present, withheld unsupported-interpretation")
    assert alternative.read_bytes() == variant
    assert path.read_bytes() == data

verify()
print("Loom products and both pinned archives unchanged")
