"""Deterministic task routing while preserving Claude for final judgement."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ModelRoute:
    """A selected model/tool route and the Claude preservation policy."""

    model: str
    reason: str
    preserve_claude: bool


_COMPLEXITIES = {"low", "normal", "high"}


def route_task(task: str, complexity: str = "normal") -> ModelRoute:
    """Route by task keywords and complexity; Claude remains final reviewer."""
    level = complexity.lower()
    if level not in _COMPLEXITIES:
        raise ValueError(f"Unknown complexity: {complexity}")

    words = set(re.findall(r"[a-z0-9]+", task.lower()))
    high_complexity_task = {"high", "complexity"}.issubset(words)
    if level == "high" or high_complexity_task or words.intersection({"eval", "evaluation", "verification", "verify", "review", "judgement", "judgment"}):
        model = "Claude"
        reason = "Judgement, verification, or high-complexity work stays with Claude."
    elif words.intersection({"montecarlo", "simulation", "simulate", "monte"}):
        model = "DeepSeek"
        reason = "Simulation work routes to DeepSeek."
    elif words.intersection({"algebra", "math", "mathematics", "ev", "kelly"}):
        model = "Gemini"
        reason = "Algebra, expected-value, and Kelly work routes to Gemini."
    elif words.intersection({"screenshot", "chart", "dashboard", "visual"}):
        model = "Playwright/Obscura tooling"
        reason = "Visual QA routes to screenshot tooling."
    elif level == "low" or words.intersection({"draft", "drafting", "routine"}):
        model = "fast/cheap model"
        reason = "Routine drafting uses a cheaper, faster model."
    else:
        model = "Claude"
        reason = "Default route for unclassified work."
    return ModelRoute(
        model=model,
        reason=f"{reason} Claude remains the final reviewer.",
        preserve_claude=True,
    )
