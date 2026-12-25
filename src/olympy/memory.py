"""Small in-memory mistake-to-rule store."""

from dataclasses import dataclass
import re
from typing import Iterable


@dataclass(frozen=True)
class Mistake:
    """A mistake record with its cause and corrective action."""

    summary: str
    cause: str
    fix: str
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Rule:
    """A reusable rule derived from a mistake or entered directly."""

    text: str
    tags: tuple[str, ...] = ()


def _tags(values: Iterable[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(str(value) for value in values))


def _keywords(text: str) -> set[str]:
    return {word.lower() for word in re.findall(r"\w+", text) if len(word) > 1}


class MemoryStore:
    """Store mistakes and the rules that help avoid repeating them."""

    def __init__(
        self, mistakes: Iterable[Mistake] = (), rules: Iterable[Rule] = ()
    ) -> None:
        self.mistakes = list(mistakes)
        self.rules = list(rules)

    def record_mistake(
        self, summary: str, cause: str, fix: str, tags: Iterable[str] = ()
    ) -> Rule:
        """Store a mistake and derive a corresponding preventative rule."""
        normalized_tags = _tags(tags)
        mistake = Mistake(summary, cause, fix, normalized_tags)
        rule = Rule(f"When {cause}, do {fix}", normalized_tags)
        self.mistakes.append(mistake)
        self.rules.append(rule)
        return rule

    def add_rule(self, text: str, tags: Iterable[str] = ()) -> Rule:
        """Add a standalone rule."""
        rule = Rule(text, _tags(tags))
        self.rules.append(rule)
        return rule

    def recall(self, query: str) -> list[Rule]:
        """Return rules whose text or tags overlap query keywords."""
        terms = _keywords(query)
        if not terms:
            return []
        return [
            rule
            for rule in self.rules
            if terms.intersection(_keywords(rule.text + " " + " ".join(rule.tags)))
        ]

    def to_dict(self) -> dict[str, list[dict[str, object]]]:
        """Serialize this store to JSON-compatible primitive values."""
        return {
            "mistakes": [
                {
                    "summary": item.summary,
                    "cause": item.cause,
                    "fix": item.fix,
                    "tags": list(item.tags),
                }
                for item in self.mistakes
            ],
            "rules": [
                {"text": rule.text, "tags": list(rule.tags)}
                for rule in self.rules
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "MemoryStore":
        """Restore a store produced by :meth:`to_dict`."""
        mistakes_data = data.get("mistakes", [])
        rules_data = data.get("rules", [])
        if not isinstance(mistakes_data, list) or not isinstance(rules_data, list):
            raise ValueError("Memory data must contain mistake and rule lists")
        mistakes = [
            Mistake(
                summary=str(item["summary"]),
                cause=str(item["cause"]),
                fix=str(item["fix"]),
                tags=_tags(item.get("tags", [])),
            )
            for item in mistakes_data
            if isinstance(item, dict)
        ]
        rules = [
            Rule(text=str(item["text"]), tags=_tags(item.get("tags", [])))
            for item in rules_data
            if isinstance(item, dict)
        ]
        if len(mistakes) != len(mistakes_data) or len(rules) != len(rules_data):
            raise ValueError("Memory records must be objects")
        return cls(mistakes, rules)
