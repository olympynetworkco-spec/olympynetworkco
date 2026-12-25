"""Tests for Markdown skill parsing and discovery."""

from pathlib import Path
import tempfile
import unittest

from olympy.skills import get_skill, load_skills, parse_skill_text


class SkillTests(unittest.TestCase):
    def test_loads_repository_skills_by_folder_name(self) -> None:
        skills = load_skills()
        self.assertEqual(len(skills), 4)
        self.assertEqual(
            {skill.name for skill in skills},
            {"chart-screenshot", "github-build", "mistakes-watchdog", "sports-swarm"},
        )
        self.assertEqual(
            [skill.name for skill in skills],
            sorted(skill.name for skill in skills),
        )
        for skill in skills:
            self.assertEqual(skill.path.parent.name, skill.name)
            self.assertIn("## When to use", skill.body)
            self.assertIn("## Steps", skill.body)
            self.assertIn("## Guardrails", skill.body)
            self.assertIn("## Output", skill.body)

    def test_get_skill_and_missing_name(self) -> None:
        self.assertEqual(get_skill("github-build").path.name, "SKILL.md")
        with self.assertRaises(KeyError):
            get_skill("absent-skill")

    def test_parse_falls_back_to_first_heading(self) -> None:
        skill = parse_skill_text("# Fallback Name\n\nA body.", "skills/fallback/SKILL.md")
        self.assertEqual(skill.name, "Fallback Name")
        self.assertEqual(skill.description, "")
        self.assertEqual(skill.body, "# Fallback Name\n\nA body.")

    def test_loads_from_explicit_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "skills" / "sample" / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text(
                "---\nname: sample\ndescription: Example\n---\n# Sample\n",
                encoding="utf-8",
            )
            self.assertEqual([skill.name for skill in load_skills(directory)], ["sample"])


if __name__ == "__main__":
    unittest.main()
