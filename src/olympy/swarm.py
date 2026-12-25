"""A small decision board with an explicit Claude approval gate."""

from dataclasses import dataclass


_AGENTS = {"robin", "muse", "alfred", "deepseek", "gemini", "claude"}
_VERDICTS = {"PASS", "FAIL", "ABSTAIN"}


@dataclass(frozen=True)
class Vote:
    """One named agent's decision and rationale."""

    agent: str
    verdict: str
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

    def add_vote(self, agent: str, verdict: str, reason: str = "") -> Vote:
        """Add a vote from a supported agent."""
        normalized_agent = agent.strip().lower()
        normalized_verdict = verdict.strip().upper()
        if normalized_agent not in _AGENTS:
            raise ValueError(f"Unknown agent: {agent}")
        if normalized_verdict not in _VERDICTS:
            raise ValueError(f"Unknown verdict: {verdict}")
        vote = Vote(agent=normalized_agent, verdict=normalized_verdict, reason=reason)
        self.votes.append(vote)
        return vote

    def decide(self) -> Decision:
        """Approve only with a Claude PASS and a non-abstaining majority."""
        votes = tuple(self.votes)
        blockers: list[str] = []
        claude_votes = [vote for vote in votes if vote.agent == "claude"]
        if not any(vote.verdict == "PASS" for vote in claude_votes):
            blockers.append("A Claude PASS is required.")
        if any(vote.verdict == "FAIL" for vote in claude_votes):
            blockers.append("Claude FAIL blocks approval.")

        counted = [vote for vote in votes if vote.verdict != "ABSTAIN"]
        passes = sum(vote.verdict == "PASS" for vote in counted)
        if counted and passes <= len(counted) // 2:
            blockers.append("A majority of non-abstaining votes must PASS.")
        elif not counted:
            blockers.append("At least one non-abstaining vote is required.")

        return Decision(approved=not blockers, blockers=tuple(blockers), votes=votes)
