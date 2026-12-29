import unittest

from commons_engine import DataError, digest, encode
from measurement.scales import PROFILE, lookup


class Identity(unittest.TestCase):
    def test_lookup_key_identity(self):
        labels = ["a", "A", "a ", " a", "01", "1", "\u00e9", "e\u0301"]
        targets = [str(i) for i in range(len(labels))]
        raw = encode(dict(profile=PROFILE, scale="nominal", source=labels, target=targets,
                          map=dict(zip(labels, targets))))
        for key, value in zip(labels, targets):
            self.assertEqual(lookup(raw, digest(raw), key)["value"], value)
        for key in ("001", "A ", 1, True):
            with self.assertRaisesRegex(DataError, "/label"):
                lookup(raw, digest(raw), key)
        for duplicate in (b'"a"', b'"\\u0061"'):
            # A last-key-wins decoder would restore exactly the expected document.
            changed = raw.replace(b'"map":{', b'"map":{' + duplicate + b':"1",', 1)
            with self.assertRaisesRegex(DataError, "duplicate JSON field"):
                lookup(changed, digest(raw), "a")
