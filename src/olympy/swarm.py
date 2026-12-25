"""A small decision board with an explicit Claude approval gate."""

from dataclasses import dataclass
from enum import Enum


_AGENTS = {"robin", "muse", "alfred", "deepseek", "gemini", "claude"}


class Verdict(str, Enum):
    """Verdicts accepted by the decision board."""

    APPROVE = "APPROVE"
    REJECT = "REJECT"
    ABSTAIN = "ABSTAIN"


def parse_verdict(value: Verdict | str) -> Verdict:
    """Normalize an allowed verdict and reject legacy PASS/FAIL values."""
    if isinstance(value, Verdict):
        return value
    if not isinstance(value, str):
        raise ValueError("Verdict must be APPROVE, REJECT, or ABSTAIN.")
    normalized = value.strip().upper()
    if normalized in {"PASS", "FAIL"}:
        raise ValueError(
            f"{value!r} is not a valid verdict; use APPROVE, REJECT, or ABSTAIN."
        )
    try:
        return Verdict(normalized)
    except ValueError as exc:
        raise ValueError(
            f"Unknown verdict {value!r}; use APPROVE, REJECT, or ABSTAIN."
        ) from exc


normalize_verdict = parse_verdict


@dataclass(frozen=True)
class Vote:
    """One named agent's decision and rationale."""

    agent: str
    verdict: Verdict
    reason: str = ""


@dataclass(frozen=True)
class Decision:
    """The board result, explanatory blockers, and votes considered."""

    approved: bool
    blockers: tuple[str, ...]
    votes: tuple[Vote, ...]


class DecisionBoard:
    """Collect agent votes and require both Claude and majority approval."""

    def __init__(self) -> None:
        self.votes: list[Vote] = []

    def add_vote(
        self, agent: str, verdict: Verdict | str, reason: str = ""
    ) -> Vote:
        """Add one vote from a supported agent."""
        if not isinstance(agent, str) or not agent.strip():
            raise ValueError("Agent name must be a non-empty string.")
        normalized_agent = agent.strip().lower()
        if normalized_agent not in _AGENTS:
            raise ValueError(f"Unknown agent: {agent}")
        if any(vote.agent == normalized_agent for vote in self.votes):
            raise ValueError(f"Agent {agent!r} has already voted.")
        vote = Vote(
            agent=normalized_agent,
            verdict=parse_verdict(verdict),
            reason=reason,
        )
        self.votes.append(vote)
        return vote

    def decide(self) -> Decision:
        """Approve only with a Claude APPROVE and a non-abstaining majority."""
        votes = tuple(self.votes)
        blockers: list[str] = []
        claude_votes = [vote for vote in votes if vote.agent == "claude"]
        if not claude_votes:
            blockers.append("A Claude APPROVE vote is required.")
        elif claude_votes[0].verdict is not Verdict.APPROVE:
            blockers.append(
                f"Claude voted {claude_votes[0].verdict.value}; Claude APPROVE is required."
            )

        counted = [vote for vote in votes if vote.verdict is not Verdict.ABSTAIN]
        approvals = sum(vote.verdict is Verdict.APPROVE for vote in counted)
        if not counted:
            blockers.append("At least one non-abstaining vote is required.")
        elif approvals <= len(counted) // 2:
            blockers.append("A majority of non-abstaining votes must APPROVE.")

        return Decision(approved=not blockers, blockers=tuple(blockers), votes=votes)
