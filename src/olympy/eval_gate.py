"""Claude-reviewed evaluation threshold and criterion floor."""

from dataclasses import dataclass
from math import isfinite
from typing import Mapping


@dataclass(frozen=True)
class EvalCase:
    """Named criterion score used by the evaluation gate."""

    criterion: str
    score: float


@dataclass(frozen=True)
class EvalResult:
    """Evaluation decision, aggregate score, and reasons it was blocked."""

    passed: bool
    blockers: tuple[str, ...]
    mean_score: float
    reviewer: str
    cases: tuple[EvalCase, ...]


class EvalGate:
    """Require a score threshold, per-criterion floor, and Claude reviewer."""

    def __init__(
        self, threshold: float = 0.8, reviewer: str = "Claude", floor: float = 0.5
    ) -> None:
        if not 0 <= threshold <= 1 or not 0 <= floor <= 1:
            raise ValueError("threshold and floor must be between 0 and 1")
        self.threshold = threshold
        self.reviewer = reviewer
        self.floor = floor

    def evaluate(self, scores: Mapping[str, float]) -> EvalResult:
        """Evaluate criterion scores, returning all applicable blockers."""
        cases = tuple(EvalCase(str(name), float(score)) for name, score in scores.items())
        if any(not isfinite(case.score) or not 0 <= case.score <= 1 for case in cases):
            raise ValueError("scores must be finite values between 0 and 1")
        mean_score = sum(case.score for case in cases) / len(cases) if cases else 0.0
        blockers: list[str] = []
        if not cases:
            blockers.append("At least one evaluation criterion is required.")
        if mean_score < self.threshold:
            blockers.append(
                f"Mean score {mean_score:.3f} is below threshold {self.threshold:.3f}."
            )
        below_floor = [case.criterion for case in cases if case.score < self.floor]
        if below_floor:
            blockers.append(
                f"Criteria below floor {self.floor:.3f}: {', '.join(below_floor)}."
            )
        if self.reviewer.strip().lower() != "claude":
            blockers.append("Claude must be the evaluation reviewer.")
        return EvalResult(
            passed=not blockers,
            blockers=tuple(blockers),
            mean_score=mean_score,
            reviewer=self.reviewer,
            cases=cases,
        )
