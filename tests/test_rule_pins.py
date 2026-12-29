import unittest

from commons_engine import DataError, digest, encode
from measurement.method import Method
from research.composite_example import method
from research.limits_example import pin


class RulePins(unittest.TestCase):
    def test_cross_path_identity(self):
        system, data = method()
        for rule in data["rules"].values():
            rule["evidence"] = pin("owner/warrant")
        for target in data["rules"].values():
            previous = target["evidence"]
            for revision in (1, 2):
                target["evidence"] = dict(previous, revision=revision, sha256="0"*64)
                raw = encode(data)
                if revision == 1:
                    with self.assertRaisesRegex(DataError, "conflicting identity"):
                        Method(raw, digest(raw), encode(system))
                else:
                    Method(raw, digest(raw), encode(system))
            target["evidence"] = previous
        raw = encode(data)
        Method(raw, digest(raw), encode(system))
