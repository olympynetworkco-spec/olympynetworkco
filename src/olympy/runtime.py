"""Shared definitions and read-only planning for Olympy agents."""

from dataclasses import dataclass
from importlib import resources
import re
from typing import Sequence

from olympy import AGENT_NAMES
from olympy.swarm import DecisionBoard, Verdict


@dataclass(frozen=True)
class AgentDefinition:
    """Metadata and capabilities declared by an agent."""

    name: str
    role: str
    layer: str
    write_policy: str
    responsibilities: tuple[str, ...]
    allowed_tools: tuple[str, ...]


@dataclass(frozen=True)
class Plan:
    """A proposed agent run that never performs repository writes."""

    agent_name: str
    repository: str
    mode: str
    steps: tuple[str, ...]
    writes_approved: bool
    delivery_status: str
    delivery_blockers: tuple[str, ...]


def _parse_agent_yaml(text: str) -> dict[str, str | tuple[str, ...]]:
    """Parse the scalar fields and simple dash lists used by agent files."""
    parsed: dict[str, str | list[str]] = {}
    list_key: str | None = None

    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - "):
            if list_key is None:
                raise ValueError("List item has no preceding key")
            value = line[4:].strip()
            if not value:
                raise ValueError("List items must not be empty")
            current = parsed[list_key]
            if not isinstance(current, list):
                raise ValueError(f"Field {list_key!r} is not a list")
            current.append(value)
            continue

        if line.startswith((" ", "\t")) or ":" not in line:
            raise ValueError(f"Unsupported agent YAML line: {line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key or key in parsed:
            raise ValueError(f"Invalid or duplicate agent field: {key!r}")
        if value:
            parsed[key] = value
            list_key = None
        else:
            parsed[key] = []
            list_key = key

    result: dict[str, str | tuple[str, ...]] = {}
    for key, value in parsed.items():
        if isinstance(value, list):
            result[key] = tuple(value)
        else:
            result[key] = value
    return result


def load_agent(name: str) -> AgentDefinition:
    """Load an agent definition from the installed package resources."""
    if name not in AGENT_NAMES:
        raise ValueError(f"Unknown agent: {name}")

    resource = resources.files("olympy").joinpath("agents", f"{name}.yaml")
    values = _parse_agent_yaml(resource.read_text(encoding="utf-8"))
    required_fields = (
        "name",
        "role",
        "layer",
        "write_policy",
        "responsibilities",
        "allowed_tools",
    )
    if any(field not in values for field in required_fields):
        raise ValueError(f"Agent {name!r} is missing required fields")

    responsibilities = values["responsibilities"]
    allowed_tools = values["allowed_tools"]
    if not isinstance(responsibilities, tuple) or not isinstance(allowed_tools, tuple):
        raise ValueError(f"Agent {name!r} list fields must be YAML lists")
    scalar_values = {
        field: values[field]
        for field in ("name", "role", "layer", "write_policy")
    }
    if any(not isinstance(value, str) for value in scalar_values.values()):
        raise ValueError(f"Agent {name!r} scalar fields must be strings")
    return AgentDefinition(
        **scalar_values,
        responsibilities=responsibilities,
        allowed_tools=allowed_tools,
    )


def _validate_repository(repository: str) -> None:
    parts = repository.split("/")
    if (
        len(parts) != 2
        or any(part in {"", ".", ".."} for part in parts)
        or any(re.fullmatch(r"[A-Za-z0-9_.-]+", part) is None for part in parts)
    ):
        raise ValueError("Repository must be in owner/name format")


def build_plan(
    agent_name: str,
    repository: str,
    approve_write: bool = False,
    votes: Sequence[tuple[str, Verdict | str]] | None = None,
) -> Plan:
    """Build a plan without performing any GitHub operations."""
    load_agent(agent_name)
    _validate_repository(repository)
    writes_approved = approve_write is True
    board = DecisionBoard()
    for agent, verdict in votes or ():
        board.add_vote(agent, verdict)
    decision = board.decide()
    return Plan(
        agent_name=agent_name,
        repository=repository,
        mode="write-approved" if writes_approved else "read-only",
        steps=(
            "Load agent definition",
            "Inspect repository read-only",
            "Draft plan",
            "Request user approval before writes",
        ),
        writes_approved=writes_approved,
        delivery_status="APPROVED" if decision.approved else "BLOCKED",
        delivery_blockers=decision.blockers,
    )
