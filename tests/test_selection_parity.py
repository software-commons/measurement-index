import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.selection_checks import replay as audit


class BoundReplay(unittest.TestCase):
    def test_edition_gate(self):
        claim = dict(id="example", kind="claim", revision=1)
        build = dict(selection=audit.SELECTION_PIN, outputs={audit.REPORT: audit.REPORT_PIN}, claims=[claim])
        result = dict(ok=True, builds=[build, build], eligible=[["claim", "example", 1]])
        with patch.object(audit.integrated, "build") as build_product:
            for pending, discovery, message in (
                    (True, [], "unresolved"), (False, [["source", "test", 1]], "discovery-only")):
                result["editions"] = [dict(claim=result["eligible"][0], pending=pending,
                                           sources=[], discovery_only=discovery)]
                with self.assertRaisesRegex(ValueError, message):
                    audit.replay(audit.restore(json.loads(json.dumps(result))), None, None)
            build_product.assert_not_called()

    def test_checker_identity_and_process_exit(self):
        with TemporaryDirectory() as tmp, patch.object(audit.subprocess, "check_output") as invoke:
            output = Path(tmp) / "replay"
            with patch.object(audit, "ORACLE", "0" * 64), self.assertRaisesRegex(ValueError, "oracle"):
                audit.run(None, None, None, output)
            invoke.assert_not_called()
            invoke.side_effect = audit.subprocess.CalledProcessError(1, "oracle")
            output = Path(tmp) / "another"
            with self.assertRaises(audit.subprocess.CalledProcessError):
                audit.run(None, None, None, output)
            self.assertFalse((output / "complete.json").exists())
