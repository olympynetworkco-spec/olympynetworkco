"""A lightweight verification gate for named checks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    """The result and optional detail for one verification check."""

    name: str
    passed: bool
    detail: str = ""


@dataclass(frozen=True)
class VerificationReport:
    """Aggregate verification result with failed checks as blockers."""

    passed: bool
    blockers: tuple[Check, ...]
    checks: tuple[Check, ...]


def verify(checks: list[Check] | tuple[Check, ...]) -> VerificationReport:
    """Pass only when at least one check exists and every check passes."""
    collected = tuple(checks)
    blockers = tuple(check for check in collected if not check.passed)
    return VerificationReport(
        passed=bool(collected) and not blockers,
        blockers=blockers,
        checks=collected,
    )


class VerificationGate:
    """Build and evaluate a collection of named verification checks."""

    def __init__(self) -> None:
        self.checks: list[Check] = []

    def add(self, name: str, passed: bool, detail: str = "") -> Check:
        """Add a check and return the stored check."""
        check = Check(name=name, passed=bool(passed), detail=detail)
        self.checks.append(check)
        return check

    def evaluate(self) -> VerificationReport:
        """Evaluate the checks currently in the gate."""
        return verify(self.checks)
