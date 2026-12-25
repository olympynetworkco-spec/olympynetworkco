"""Tests for expected-value, implied-probability, and Kelly helpers."""

import unittest

from olympy.algebra import (
    break_even_probability,
    expected_value,
    fractional_kelly,
    implied_probability,
    kelly_fraction,
)


class AlgebraTests(unittest.TestCase):
    def test_known_expected_value_probability_and_kelly(self) -> None:
        self.assertAlmostEqual(expected_value(0.6, 100, -100), 20)
        self.assertAlmostEqual(implied_probability(2.0), 0.5)
        self.assertAlmostEqual(break_even_probability(100, -100), 0.5)
        self.assertAlmostEqual(kelly_fraction(0.6, 2.0), 0.2)
        self.assertAlmostEqual(fractional_kelly(0.6, 2.0), 0.1)
        self.assertEqual(kelly_fraction(0.2, 2.0), 0.0)

    def test_invalid_probability_odds_and_fraction(self) -> None:
        for call in (
            lambda: expected_value(1.1, 1, -1),
            lambda: implied_probability(1),
            lambda: kelly_fraction(-0.1, 2),
            lambda: fractional_kelly(0.5, 2, 1.5),
            lambda: break_even_probability(1, 1),
        ):
            with self.subTest(call=call), self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
