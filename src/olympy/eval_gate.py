"""Claude-reviewed evaluation gate for candidate picks."""

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from olympy.swarm import Verdict, parse_verdict


MIN_EDGE = 0.02


@dataclass(frozen=True)
class Candidate:
    """Values checked before a candidate pick can pass the gate."""

    selection_type: str
    expected_value: float
    edge: float | None = None
    claude_vote: Verdict | str | None = None
    scores: Mapping[str, float] | None = None


@dataclass(frozen=True)
class EvalResult:
    """Evaluation decision, blockers, and the values considered."""

    passed: bool
    blockers: tuple[str, ...]
    selection_type: str
    expected_value: float
    edge: float | None
    claude_vote: Verdict | None
    scores: tuple[tuple[str, float], ...]

    @property
    def checked_values(self) -> tuple[tuple[str, object], ...]:
        """Return the candidate values evaluated by the gate."""
        return (
            ("selection_type", self.selection_type),
            ("expected_value", self.expected_value),
            ("edge", self.edge),
            ("claude_vote", self.claude_vote),
            ("scores", self.scores),
        )


def _validate_number(name: str, value: float, *, optional: bool = False) -> None:
    if optional and value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a finite number.")
    try:
        finite = isfinite(value)
    except OverflowError as exc:
        raise ValueError(f"{name} must be a finite number.") from exc
    if not finite:
        raise ValueError(f"{name} must be a finite number.")


def evaluate_candidate(candidate: Candidate) -> EvalResult:
    """Pass only a single pick meeting the price/EV edge and Claude gate."""
    if not isinstance(candidate, Candidate):
        raise TypeError("candidate must be a Candidate.")
    _validate_number("expected_value", candidate.expected_value)
    _validate_number("edge", candidate.edge, optional=True)
    if not isinstance(candidate.selection_type, str):
        raise TypeError("selection_type must be a string.")

    normalized_type = candidate.selection_type.strip().lower()
    blockers: list[str] = []
    if normalized_type != "single":
        blockers.append("Only single selections are allowed.")
    if candidate.expected_value < MIN_EDGE:
        blockers.append(
            f"Expected value must be at least {MIN_EDGE:.2f}."
        )
    if candidate.edge is not None and candidate.edge < MIN_EDGE:
        blockers.append(f"Edge must be at least {MIN_EDGE:.2f}.")

    claude_vote: Verdict | None = None
    if candidate.claude_vote is None:
        blockers.append("A Claude APPROVE vote is required.")
    else:
        claude_vote = parse_verdict(candidate.claude_vote)
        if claude_vote is not Verdict.APPROVE:
            blockers.append(
                f"Claude voted {claude_vote.value}; Claude APPROVE is required."
            )

    if candidate.scores is not None and not isinstance(candidate.scores, Mapping):
        raise TypeError("scores must be a mapping of names to finite numbers.")
    scores = tuple((str(name), score) for name, score in (candidate.scores or {}).items())
    for name, score in scores:
        _validate_number(f"score {name!r}", score)

    return EvalResult(
        passed=not blockers,
        blockers=tuple(blockers),
        selection_type=normalized_type,
        expected_value=float(candidate.expected_value),
        edge=None if candidate.edge is None else float(candidate.edge),
        claude_vote=claude_vote,
        scores=tuple((name, float(score)) for name, score in scores),
    )


evaluate = evaluate_candidate
