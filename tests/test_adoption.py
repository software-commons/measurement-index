import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLICY = "ab26f278422772f2d9e5d4dd016407d14372a710"
DIGEST = "14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce"


class Adoption(unittest.TestCase):
    def test_reader_pin(self):
        from commons_engine import VERSION
        self.assertEqual(VERSION, "1.1.1")
        workflow = (ROOT / ".github/workflows/domain.yml").read_text()
        self.assertIn("repository: software-commons/commons-engine\n"
                      "          ref: a86b40ced8a6c064b47033a14bcfcbd16f16a35f\n", workflow)

    def test_pins(self):
        caller = (ROOT / ".github/workflows/sces-ci.yml").read_text()
        self.assertIn("sces-validate.yml@" + POLICY, caller)
        self.assertIn("policy-ref: " + POLICY, caller)
        agents = (ROOT / "AGENTS.md").read_text()
        for pin in (POLICY, DIGEST, "efaa64cf272f219f03ea78433f0db3d05182d8a3"):
            self.assertIn(pin, agents)
        manifest = json.loads((ROOT / "sces/adoption.json").read_bytes())
        self.assertEqual(manifest["policy_sha256"], DIGEST)
        self.assertEqual(manifest["repository"], "software-commons/measurement-index")
        self.assertEqual(manifest["mode"], "index")
        self.assertIn("sces/** -text", (ROOT / ".gitattributes").read_text().splitlines())
        for key in ("comparison", "operation", "identity-boundary", "cross-index", "conversion"):
            self.assertTrue(manifest["predicates"][key]["targeted_review"])

    def test_no_unchecked_selection(self):
        if (ROOT / "sces/publication.json").exists():
            self.fail("Activate protected knowledge and domain release checks before selection")
