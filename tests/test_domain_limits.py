"""Check saved probes without launching containers or relying on local runtime speeds."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from research.release import capacity_check as host, domain_limits as domain


class CorrectedCapacity(unittest.TestCase):
    def test_reviewed_trials(self):
        root = host.DRIVER.with_name("domain-observation")
        entries = {p.name: host.pin(p.read_bytes()) for p in root.iterdir()}
        self.assertEqual(host.pin(json.dumps(entries, sort_keys=True).encode()),
                         "30888cd0029fb685a2ee3643c841de4768dbe2be6e175093f42f1754b54785e4")
        settings = json.loads((root / "config.json").read_bytes())
        distribution = settings["distribution"]
        expected = host.config(Path(domain.__file__).read_bytes(), distribution)
        expected["helper"] = host.pin(host.DRIVER.read_bytes())
        self.assertEqual(settings, expected)
        oracle = json.loads(host.DRIVER.with_name("domain-expected-166.json").read_bytes())
        self.assertEqual(oracle["driver"], settings["driver"])
        for key in domain.LIMITS:
            raw = (root / (key + ".json")).read_bytes()
            host.confirm(raw, key, distribution, domain=True)
            for field in ("output", "request", "size", "error"):
                altered = json.loads(raw)
                altered["trials"][1][field] = "substitute"
                with self.assertRaisesRegex(ValueError, "different domain observation"):
                    host.confirm(json.dumps(altered), key, distribution, domain=True)

    def test_exception_required(self):
        with patch("measurement.covariance.propagate", return_value={"unsupported": "integer-bits"}):
            with self.assertRaisesRegex(ValueError, "limit did not raise"):
                domain.trial("right", 4097, b"fixture")

    def test_bound_work(self):
        n = 64
        # Every off-diagonal is positive through elimination for I + 11^T.
        divisions = n * (n-1) // 2
        updates = sum(k * (k+1) for k in range(n))
        propagation = 2*n**3 + n*n*(n+1)
        self.assertEqual(divisions + updates + propagation, 879904)
        self.assertLess(divisions + updates + propagation, 1048576)
