"""Tests for approved-only swarm decisions."""

import unittest

from olympy.swarm import DecisionBoard, Verdict, parse_verdict


class RouterSwarmTests(unittest.TestCase):
    def test_allowed_verdicts_parse_from_enums_and_case_insensitive_strings(self) -> None:
        for value, expected in (
            (Verdict.APPROVE, Verdict.APPROVE),
            ("approve", Verdict.APPROVE),
            ("ReJeCt", Verdict.REJECT),
            ("ABSTAIN", Verdict.ABSTAIN),
        ):
            with self.subTest(value=value):
                self.assertIs(parse_verdict(value), expected)

    def test_legacy_verdicts_are_rejected_loudly(self) -> None:
        for verdict in ("PASS", "pass", "FAIL", "fail"):
            with self.subTest(verdict=verdict):
                with self.assertRaisesRegex(ValueError, "APPROVE, REJECT, or ABSTAIN"):
                    parse_verdict(verdict)
                board = DecisionBoard()
                with self.assertRaises(ValueError):
                    board.add_vote("Claude", verdict)

    def test_agent_can_vote_only_once_case_insensitively(self) -> None:
        board = DecisionBoard()
        board.add_vote("Robin", "APPROVE")
        with self.assertRaisesRegex(ValueError, "already voted"):
            board.add_vote("rObIn", "REJECT")

    def test_claude_approval_and_non_abstaining_majority_approve(self) -> None:
        board = DecisionBoard()
        board.add_vote("Claude", Verdict.APPROVE)
        board.add_vote("Robin", "approve")
        board.add_vote("Muse", "REJECT")
        decision = board.decide()
        self.assertTrue(decision.approved)
        self.assertEqual(decision.blockers, ())

    def test_missing_or_non_approving_claude_blocks(self) -> None:
        cases = (
            (("Robin", "APPROVE"), ("Muse", "APPROVE")),
            (("Claude", "ABSTAIN"), ("Robin", "APPROVE"), ("Muse", "APPROVE")),
            (("Claude", "REJECT"), ("Robin", "APPROVE"), ("Muse", "APPROVE")),
        )
        for votes in cases:
            with self.subTest(votes=votes):
                board = DecisionBoard()
                for agent, verdict in votes:
                    board.add_vote(agent, verdict)
                decision = board.decide()
                self.assertFalse(decision.approved)
                self.assertTrue(any("Claude APPROVE" in blocker for blocker in decision.blockers))

    def test_majority_rule_counts_only_non_abstaining_votes(self) -> None:
        approved = DecisionBoard()
        approved.add_vote("Claude", "APPROVE")
        approved.add_vote("Robin", "APPROVE")
        approved.add_vote("Muse", "ABSTAIN")
        self.assertTrue(approved.decide().approved)

        rejected = DecisionBoard()
        rejected.add_vote("Claude", "APPROVE")
        rejected.add_vote("Robin", "REJECT")
        rejected.add_vote("Muse", "ABSTAIN")
        self.assertFalse(rejected.decide().approved)


if __name__ == "__main__":
    unittest.main()
