"""Tests for mistake memory and verification gates."""

import unittest

from olympy.memory import MemoryStore
from olympy.eval_gate import EvalGate
from olympy.verify import VerificationGate, verify


class MemoryVerifyTests(unittest.TestCase):
    def test_mistake_rule_recall_and_round_trip(self) -> None:
        store = MemoryStore()
        rule = store.record_mistake(
            "Skipped validation", "tests were omitted", "run the test suite", ("testing",)
        )
        self.assertEqual(rule.text, "When tests were omitted, do run the test suite")
        self.assertEqual(store.recall("testing"), [rule])
        restored = MemoryStore.from_dict(store.to_dict())
        self.assertEqual(restored.to_dict(), store.to_dict())

    def test_verification_pass_block_and_empty_gate(self) -> None:
        self.assertFalse(verify([]).passed)
        gate = VerificationGate()
        gate.add("unit tests", True, "all passing")
        self.assertTrue(gate.evaluate().passed)
        gate.add("lint", False, "format issue")
        report = gate.evaluate()
        self.assertFalse(report.passed)
        self.assertEqual([check.name for check in report.blockers], ["lint"])

    def test_eval_threshold_floor_and_reviewer(self) -> None:
        gate = EvalGate(threshold=0.8, floor=0.5)
        self.assertTrue(gate.evaluate({"accuracy": 0.9, "safety": 0.8}).passed)
        self.assertFalse(gate.evaluate({"accuracy": 0.9, "safety": 0.4}).passed)
        self.assertFalse(EvalGate(threshold=0.95).evaluate({"quality": 0.8}).passed)
        self.assertFalse(
            EvalGate(reviewer="Gemini").evaluate({"quality": 1.0}).passed
        )


if __name__ == "__main__":
    unittest.main()
