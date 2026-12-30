"""Synthetic control cases for the distribution inventory only."""

import unittest

from commons_engine import digest, encode
from research.release.distribution import archive
from research.release.materials import basis, path, unpack


def ref(name, kind="claim", revision=1):
    return dict(kind=kind, id=name, revision=revision)


def row(claim, parent):
    return dict(claim=claim, dependencies=[dict(ref("edge-" + claim["id"], "dependency"),
                                                claim=claim, basis=parent)])


def registry(rows, sources):
    return {path(item): encode(item) for r in rows for item in [r["claim"], *r["dependencies"]]} | {
        path(source): encode(dict(source, upstream=parents)) for source, parents in sources}


class Materials(unittest.TestCase):
    def test_premise_and_source_closure(self):
        first, second = ref("origin", "source"), ref("origin", "source", 2)
        a, b = ref("base"), ref("derived")
        rows = [row(a, second), row(b, a)]
        files = registry(rows, [(first, []), (second, [first])])
        self.assertEqual(basis(rows, files)[path(b)]["sources"], [path(first), path(second)])
        files[path(a)] = encode(b)
        with self.assertRaisesRegex(ValueError, "claim mismatch"):
            basis(rows, files)

    def test_no_cycles(self):
        a, b = ref("one"), ref("two")
        s = ref("source", "source")
        for rows, owners in (([row(a, b), row(b, a)], []), ([row(a, s)], [(s, [s])])):
            with self.assertRaisesRegex(ValueError, "circular basis"):
                basis(rows, registry(rows, owners))

    def test_unbound_dependencies(self):
        a, b = ref("one"), ref("two")
        rows = [row(a, b)]
        with self.assertRaises(KeyError):
            basis(rows, registry(rows, []))
        rows[0]["dependencies"][0]["claim"] = b
        with self.assertRaisesRegex(ValueError, "dependency mismatch"):
            basis(rows, registry(rows, []))

    def test_inventory_checks_bytes(self):
        for member, data in (("text", b"same"), ("text", b"changed"), ("original.PDF", b"same")):
            raw = archive({member: data, "index": encode(dict(files={member: digest(b"same")}))})
            if member == "text" and data == b"same":
                self.assertEqual(unpack(raw, "index", "files", 2)[0][member], data)
            else:
                with self.assertRaises(ValueError):
                    unpack(raw, "index", "files", 2)
