"""Tests for deterministic model routing and swarm decisions."""

import unittest

from olympy.router import route_task
from olympy.swarm import DecisionBoard


class RouterSwarmTests(unittest.TestCase):
    def test_routes_and_preserves_claude(self) -> None:
        for task, complexity, model in (
            ("evaluation gate", "normal", "Claude"),
            ("draft a plan", "high", "Claude"),
            ("montecarlo simulation", "normal", "DeepSeek"),
            ("algebra expected EV Kelly", "normal", "Gemini"),
        ):
            with self.subTest(task=task):
                route = route_task(task, complexity)
                self.assertEqual(route.model, model)
                self.assertTrue(route.preserve_claude)
                self.assertIn("Claude", route.reason)
        with self.assertRaises(ValueError):
            route_task("draft", "extreme")

    def test_claude_pass_required_and_claude_fail_blocks(self) -> None:
        board = DecisionBoard()
        board.add_vote("Robin", "PASS")
        board.add_vote("Muse", "PASS")
        self.assertFalse(board.decide().approved)
        board.add_vote("Claude", "PASS", "review complete")
        self.assertTrue(board.decide().approved)

        blocked = DecisionBoard()
        blocked.add_vote("Robin", "PASS")
        blocked.add_vote("Claude", "FAIL")
        blocked.add_vote("Muse", "PASS")
        self.assertFalse(blocked.decide().approved)

    def test_majority_excludes_abstentions(self) -> None:
        board = DecisionBoard()
        board.add_vote("Claude", "PASS")
        board.add_vote("Robin", "FAIL")
        board.add_vote("Muse", "ABSTAIN")
        self.assertFalse(board.decide().approved)


if __name__ == "__main__":
    unittest.main()
