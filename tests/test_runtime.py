"""Tests for agent loading, planning, and GitHub write approval."""

import unittest

from olympy import AGENT_NAMES
from olympy.runtime import build_plan, load_agent
from olympy.tools.github import GitHubTarget, ensure_write_approved


class RuntimeTests(unittest.TestCase):
    def test_all_agents_load_with_expected_layers(self) -> None:
        expected_layers = {
            "robin": "intel",
            "muse": "manager",
            "alfred": "local-server",
        }
        self.assertEqual(AGENT_NAMES, tuple(expected_layers))
        for name, layer in expected_layers.items():
            with self.subTest(agent=name):
                agent = load_agent(name)
                self.assertEqual(agent.layer, layer)
                self.assertGreaterEqual(len(agent.responsibilities), 3)
                self.assertEqual(agent.write_policy, "approval-required")

    def test_default_plan_is_read_only_and_requires_approval(self) -> None:
        plan = build_plan("robin", "octo/project")
        self.assertEqual(plan.mode, "read-only")
        self.assertFalse(plan.writes_approved)
        self.assertIn("Request user approval before writes", plan.steps)

    def test_explicit_approval_marks_writes_approved(self) -> None:
        plan = build_plan("muse", "octo/project", approve_write=True)
        self.assertEqual(plan.mode, "write-approved")
        self.assertTrue(plan.writes_approved)

    def test_invalid_repository_names_raise_value_error(self) -> None:
        for repository in ("octo", "octo/project/extra", "/project", "octo/"):
            with self.subTest(repository=repository):
                with self.assertRaises(ValueError):
                    build_plan("robin", repository)
        with self.assertRaises(ValueError):
            GitHubTarget.parse("octo/project/extra")

    def test_write_guard_requires_approval(self) -> None:
        with self.assertRaises(PermissionError):
            ensure_write_approved(False)
        ensure_write_approved(True)


if __name__ == "__main__":
    unittest.main()
