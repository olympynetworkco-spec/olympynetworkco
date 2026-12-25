"""GitHub target parsing and explicit write-approval guards."""

from dataclasses import dataclass
import re


READ_ONLY_OPERATIONS = (
    "get_repository",
    "list_issues",
    "list_pull_requests",
    "search_code",
)
WRITE_OPERATIONS = (
    "create_issue",
    "create_pull_request",
    "update_issue",
    "update_pull_request",
)


@dataclass(frozen=True)
class GitHubTarget:
    """A validated GitHub owner/repository pair."""

    owner: str
    name: str

    @classmethod
    def parse(cls, repository: str) -> "GitHubTarget":
        """Parse and validate a repository in owner/name format."""
        parts = repository.split("/")
        if (
            len(parts) != 2
            or any(part in {"", ".", ".."} for part in parts)
            or any(
                re.fullmatch(r"[A-Za-z0-9_.-]+", part) is None for part in parts
            )
        ):
            raise ValueError("Repository must be in owner/name format")
        return cls(owner=parts[0], name=parts[1])


def ensure_write_approved(approved: bool) -> None:
    """Require explicit approval before a GitHub write operation."""
    if approved is not True:
        raise PermissionError("Explicit user approval is required for GitHub writes")
