"""A wording revision keeps its exact source, scope and research history."""
from copy import deepcopy
from pathlib import Path
import unittest

from commons_engine import digest, encode, parse
from research.release.restatement import rebind, record, ref


def fixture():
    root = Path(__file__).resolve().parents[1]
    registry = {}
    spec = dict(bindings={}, evidence={}, verification={}, artifacts={}, resolution="a"*64)

    def add(path):
        registry[path] = (root / path).read_bytes()
        return parse(registry[path])

    for rev in (1, 2):
        path = record(ref("claim", "authority-gaps", rev))
        claim = add(path)
        edge = record(ref("dependency", "authority-gaps-entry", rev))
        add(edge)
        state = record(ref("disposition", "authority-gaps" if rev == 1 else "authority-gaps-r2", 1))
        event = add(state)
        if rev == 1:
            for key in [path, edge, state]:
                spec["evidence"][key] = registry[key].decode()
            spec["bindings"][path] = dict(dependencies=[edge], disposition=state,
                                          uses=[dict(original_index=0, use=claim["statement"]),
                                                dict(original_index=1, use="scope")])
        for field in ("research", "review"):
            key = record(event[field])
            trace = add(key)["run"]["trace"]
            artifact = trace["path"]
            registry[artifact] = (root / artifact).read_bytes()
            if rev == 1:
                spec["verification"][key] = digest(registry[key])
                spec["artifacts"][artifact] = dict(sha256=trace["sha256"], size=len(registry[artifact]),
                                                   owners=[key, "shared"])
    add(record(ref("disposition", "authority-gaps", 2)))
    return spec, registry, artifact


class Restatement(unittest.TestCase):
    def test_preserve_history_and_shared_evidence(self):
        spec, registry, _ = fixture()
        before = deepcopy((spec, registry))
        result, journal = rebind(spec, registry, ["authority-gaps"])
        self.assertEqual(before, (spec, registry))
        self.assertEqual(result["resolution"], digest(encode(journal)))
        self.assertEqual(journal["predecessor"], spec["resolution"])
        links = journal["links"][0]["occurrences"]
        self.assertEqual([row["before"] == row["after"] for row in links], [False, True])
        for key in spec["artifacts"]:
            self.assertEqual(result["artifacts"][key]["owners"], ["shared"])
        self.assertEqual(len(result["artifacts"]), 4)

    def test_substitutions(self):
        for key, change in [
            (ref("claim", "authority-gaps", 2), dict(scope={})),
            (ref("dependency", "authority-gaps-entry", 2), dict(citation={})),
            (ref("disposition", "authority-gaps", 2), dict(successor=ref("claim", "other", 2))),
            (ref("verification", "authority-gaps-wording-review", 1), dict(conclusion="unsupported")),
            (ref("claim", "authority-gaps", 1), dict(statement="replacement")),
        ]:
            spec, registry, _ = fixture()
            path = record(key)
            registry[path] = encode(parse(registry[path]) | change)
            with self.subTest(key=key), self.assertRaises(ValueError):
                rebind(spec, registry, ["authority-gaps"])

    def test_reject_stale_use_and_changed_trace(self):
        spec, registry, artifact = fixture()
        with self.assertRaisesRegex(ValueError, "trace drift"):
            rebind(spec, registry | {artifact: b"altered"}, ["authority-gaps"])
        spec["other"] = next(iter(spec["bindings"].values()))["uses"][0]["use"]
        with self.assertRaisesRegex(ValueError, "retired"):
            rebind(spec, registry, ["authority-gaps"])
