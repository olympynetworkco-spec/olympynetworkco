"""Expected-value, implied-probability, and Kelly calculations."""

from math import isfinite


def _validate_probability(probability: float) -> None:
    if not isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("probability must be between 0 and 1")


def _validate_odds(decimal_odds: float) -> None:
    if not isfinite(decimal_odds) or decimal_odds <= 1:
        raise ValueError("decimal odds must be greater than 1")


def expected_value(probability: float, win: float, loss: float) -> float:
    """Calculate expected value given the net win and loss outcomes."""
    _validate_probability(probability)
    return probability * win + (1 - probability) * loss


def implied_probability(decimal_odds: float) -> float:
    """Convert decimal odds to their implied probability."""
    _validate_odds(decimal_odds)
    return 1 / decimal_odds


def break_even_probability(win: float, loss: float) -> float:
    """Calculate the probability at which expected value is zero."""
    if win == loss:
        raise ValueError("win and loss must differ to calculate break-even")
    return -loss / (win - loss)


def kelly_fraction(probability: float, decimal_odds: float) -> float:
    """Calculate full Kelly stake fraction, clamped to the [0, 1] range."""
    _validate_probability(probability)
    _validate_odds(decimal_odds)
    net_odds = decimal_odds - 1
    return min(1.0, max(0.0, (net_odds * probability - (1 - probability)) / net_odds))


def fractional_kelly(
    probability: float, decimal_odds: float, fraction: float = 0.5
) -> float:
    """Scale full Kelly by a validated fraction between zero and one."""
    if not isfinite(fraction) or not 0 <= fraction <= 1:
        raise ValueError("fraction must be between 0 and 1")
    return kelly_fraction(probability, decimal_odds) * fraction
