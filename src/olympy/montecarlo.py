"""Seeded Monte Carlo helpers for binary outcomes and payouts."""

from dataclasses import dataclass
from math import isfinite
import random


@dataclass(frozen=True)
class SimulationResult:
    """Observed binary-trial results and estimated uncertainty."""

    trials: int
    successes: int
    rate: float
    expected_rate: float
    std_error: float

    @property
    def interval_95(self) -> tuple[float, float]:
        """Return the normal-approximation 95% interval, clipped to [0, 1]."""
        margin = 1.96 * self.std_error
        return max(0.0, self.rate - margin), min(1.0, self.rate + margin)


def _validate(probability: float, trials: int) -> None:
    if not isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("probability must be between 0 and 1")
    if isinstance(trials, bool) or not isinstance(trials, int) or trials <= 0:
        raise ValueError("trials must be a positive integer")


def simulate(
    probability: float, trials: int = 10_000, seed: int | None = 0
) -> SimulationResult:
    """Simulate Bernoulli trials reproducibly with a local random generator."""
    _validate(probability, trials)
    generator = random.Random(seed)
    successes = sum(generator.random() < probability for _ in range(trials))
    rate = successes / trials
    return SimulationResult(
        trials=trials,
        successes=successes,
        rate=rate,
        expected_rate=probability,
        std_error=(probability * (1 - probability) / trials) ** 0.5,
    )


def simulate_payout(
    probability: float,
    win: float,
    loss: float,
    trials: int = 10_000,
    seed: int | None = 0,
) -> float:
    """Return the mean sampled payout for win/loss outcomes."""
    _validate(probability, trials)
    generator = random.Random(seed)
    payouts = (win if generator.random() < probability else loss for _ in range(trials))
    return sum(payouts) / trials
