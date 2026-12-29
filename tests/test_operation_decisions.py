import unittest

from research.obligation_review import pin
from research.operation_decisions import verify_control, verify_use


class DecisionTraceTests(unittest.TestCase):
    def test_review_and_replay_must_match(self):
        control = dict(operation="op/add", branch="malformed", family="scalar",
                       receipt="r", roles={"host": []}, decision="accept",
                       coupled_rejection=None, origin="independent-answer")
        entry = dict(review=pin(control), roles=False, decision="accept", receipt="r", coupled=None)
        replay = dict(operation="op/add", branch="malformed", origin="independent-answer", scope="s",
                      review=pin(control), receipt="r", restriction="accept", roles=False)
        args = ("op/add", "scalar", "op/add/malformed", "s")
        verify_control(*args, control, entry, replay)
        for change in (dict(scope="other"), dict(roles=True), dict(receipt="different"), dict(review="foreign"),
                       dict(branch="supported"), dict(restriction="narrow")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_control(*args, control, entry, replay | change)
        with self.assertRaises(ValueError):
            verify_control("op/add", "scalar", "op/add", "s", control, entry, replay)
        with self.assertRaises(ValueError):
            verify_control(*args, control | dict(roles={"host": ["extra"]}), entry, replay)

    def test_use_identity(self):
        use = dict(operation="op/add", control="c", original_index=2, role="host")
        link = dict(path="p", index=2, binding=pin(use), state="retained", control="c")
        bindings = {("p", 2): use}
        verify_use("op/add", link, bindings)
        verify_use("op/add", link | dict(state="withheld"), {})
        for change in (dict(index=3), dict(state="withheld"), dict(control="other"),
                       dict(binding="foreign"), dict(state="unknown")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_use("op/add", link | change, bindings)
