"""Check published development examples against local schemas and the domain reader."""

from pathlib import Path
import re

from commons_engine import encode, parse
from jsonschema import Draft202012Validator, RefResolver

from measurement.expression import evaluate


def check(root):
    directory = root / "schemas" / "domain"
    resources = {path.as_uri(): parse(path.read_bytes()) for path in directory.glob("*.schema.json")}
    for schema in resources.values():
        Draft202012Validator.check_schema(schema)
    uri = (directory / "expression.schema.json").as_uri()
    schema = resources[uri]

    def offline(uri):
        raise ValueError(f"unexpected resource {uri}")

    resolver = RefResolver(uri, schema, store=resources,
                           handlers={scheme: offline for scheme in ("https", "http", "file")})
    validator = Draft202012Validator(schema, resolver=resolver)
    text = (root / "docs/expressions.md").read_text(encoding="utf-8")
    example, = re.findall(r"```json\n(.*?)\n```", text, re.S)
    document = parse(example.encode())
    validator.validate(document)
    inputs, = re.findall(r"For inputs `(.*?)`", text)
    values = parse(inputs.encode())
    for guard, n, d in ((True, "3", "2"), (False, "3", "1")):
        result = evaluate(encode(document), encode(dict(values, eligible=guard)))
        if result.get("value") != {"numerator": n, "denominator": d}:
            raise ValueError("incorrect branch result")
    for bad in ("01", "-0", "1\n", True, 0):
        example = dict(document, result={"type": "rational",
                                         "literal": {"numerator": bad, "denominator": "1"}})
        if validator.is_valid(example):
            raise ValueError("invalid rational syntax accepted")


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])
    print("Checked domain schemas, scalar example and malformed rational controls.")
