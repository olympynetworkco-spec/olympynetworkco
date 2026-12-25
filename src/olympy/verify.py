"""A lightweight verification gate for named checks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    """The result and optional detail for one verification check."""

    name: str
    passed: bool
    detail: str = ""

    def __post_init__(self) -> None:
        if type(self.passed) is not bool:
            raise TypeError("Check.passed must be a bool.")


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
    if not collected:
        blockers = (Check("verification checks", False, "At least one check is required."),)
    return VerificationReport(
        passed=not blockers,
        blockers=blockers,
        checks=collected,
    )


class VerificationGate:
    """Build and evaluate a collection of named verification checks."""

    def __init__(self) -> None:
        self.checks: list[Check] = []

    def add(self, name: str, passed: bool, detail: str = "") -> Check:
        """Add a check and return the stored check."""
        check = Check(name=name, passed=passed, detail=detail)
        self.checks.append(check)
        return check

    def evaluate(self) -> VerificationReport:
        """Evaluate the checks currently in the gate."""
        return verify(self.checks)
