"""Tests for seeded Monte Carlo simulation."""

import unittest

from olympy.montecarlo import simulate, simulate_payout


class MonteCarloTests(unittest.TestCase):
    def test_seeded_simulation_is_deterministic_and_near_expectation(self) -> None:
        first = simulate(0.4, trials=5000, seed=17)
        second = simulate(0.4, trials=5000, seed=17)
        self.assertEqual(first, second)
        self.assertAlmostEqual(first.expected_rate, 0.4)
        self.assertLess(abs(first.rate - 0.4), 0.03)
        self.assertGreaterEqual(first.successes, 0)
        self.assertLessEqual(first.successes, first.trials)

    def test_payout_and_input_validation(self) -> None:
        self.assertEqual(simulate_payout(1, 12, -3, trials=10, seed=2), 12)
        with self.assertRaises(ValueError):
            simulate(1.1)
        with self.assertRaises(ValueError):
            simulate(0.5, trials=0)


if __name__ == "__main__":
    unittest.main()
