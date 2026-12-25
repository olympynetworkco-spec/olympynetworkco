"""Load the repository's Markdown-based agent skills."""

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Skill:
    """A parsed skill definition."""

    name: str
    description: str
    path: Path
    body: str


def parse_skill_text(text: str, path: str | Path) -> Skill:
    """Parse simple YAML frontmatter and a Markdown skill body."""
    source_path = Path(path)
    content = text.strip()
    metadata: dict[str, str] = {}
    body = content

    if content.startswith("---"):
        lines = content.splitlines()
        try:
            end = lines.index("---", 1)
        except ValueError:
            end = -1
        if end >= 0:
            for line in lines[1:end]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip().strip("\"'")
            body = "\n".join(lines[end + 1:]).strip()

    heading = re.search(r"(?m)^#\s+(.+?)\s*$", body)
    name = metadata.get("name") or (heading.group(1).strip() if heading else source_path.parent.name)
    description = metadata.get("description", "")
    return Skill(name=name, description=description, path=source_path, body=body)


def _skills_root(root: str | Path | None) -> Path:
    """Resolve the repository root that contains the skills directory."""
    return Path(root) if root is not None else Path(__file__).resolve().parents[2]


def load_skills(root: str | Path | None = None) -> list[Skill]:
    """Discover and load skills/*/SKILL.md, sorted by skill name."""
    directory = _skills_root(root) / "skills"
    skills = [
        parse_skill_text(path.read_text(encoding="utf-8"), path)
        for path in directory.glob("*/SKILL.md")
        if path.is_file()
    ]
    return sorted(skills, key=lambda skill: skill.name)


def get_skill(name: str, root: str | Path | None = None) -> Skill:
    """Return a skill by name or raise KeyError when it is absent."""
    for skill in load_skills(root):
        if skill.name == name:
            return skill
    raise KeyError(name)
