"""Tests for strict verification and candidate evaluation gates."""

import unittest

from olympy.eval_gate import Candidate, MIN_EDGE, evaluate_candidate
from olympy.verify import Check, VerificationGate, verify


class MemoryVerifyTests(unittest.TestCase):
    def test_verification_passes_all_true_and_blocks_any_false(self) -> None:
        passed = verify((Check("unit", True), Check("integration", True)))
        self.assertTrue(passed.passed)
        self.assertEqual(passed.blockers, ())

        blocked = verify((Check("unit", True), Check("lint", False, "failed")))
        self.assertFalse(blocked.passed)
        self.assertEqual([check.name for check in blocked.blockers], ["lint"])

    def test_empty_verification_gate_blocks(self) -> None:
        self.assertFalse(verify(()).passed)
        gate = VerificationGate()
        report = gate.evaluate()
        self.assertFalse(report.passed)
        self.assertEqual(len(report.blockers), 1)
        self.assertIn("At least one check is required", report.blockers[0].detail)

    def test_check_and_gate_require_a_real_bool(self) -> None:
        for value in (1, 0, "true", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    Check("invalid", value)
                gate = VerificationGate()
                with self.assertRaises(TypeError):
                    gate.add("invalid", value)

    def test_eval_gate_accepts_single_at_the_edge_boundary(self) -> None:
        result = evaluate_candidate(
            Candidate("SINGLE", MIN_EDGE, edge=MIN_EDGE, claude_vote="approve")
        )
        self.assertTrue(result.passed)
        self.assertEqual(result.blockers, ())

    def test_eval_gate_blocks_low_edges_combinations_and_missing_approval(self) -> None:
        blocked_candidates = (
            Candidate("single", 0.019, edge=0.03, claude_vote="APPROVE"),
            Candidate("single", 0.03, edge=0.019, claude_vote="APPROVE"),
            Candidate("parlay", 0.03, edge=0.03, claude_vote="APPROVE"),
            Candidate("single", 0.03, edge=0.03, claude_vote="REJECT"),
            Candidate("single", 0.03, edge=0.03, claude_vote="ABSTAIN"),
            Candidate("single", 0.03, edge=0.03),
        )
        for candidate in blocked_candidates:
            with self.subTest(candidate=candidate):
                self.assertFalse(evaluate_candidate(candidate).passed)

    def test_eval_gate_rejects_legacy_verdict_and_invalid_numeric_values(self) -> None:
        with self.assertRaisesRegex(ValueError, "APPROVE, REJECT, or ABSTAIN"):
            evaluate_candidate(
                Candidate("single", 0.03, edge=0.03, claude_vote="PASS")
            )
        with self.assertRaises(TypeError):
            evaluate_candidate(
                Candidate("single", True, edge=0.03, claude_vote="APPROVE")
            )
        with self.assertRaises(ValueError):
            evaluate_candidate(
                Candidate("single", float("inf"), edge=0.03, claude_vote="APPROVE")
            )


if __name__ == "__main__":
    unittest.main()
