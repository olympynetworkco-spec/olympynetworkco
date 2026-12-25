"""Tests for agent loading, planning, and GitHub write approval."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import unittest

from olympy import AGENT_NAMES
from olympy.cli import main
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
        self.assertEqual(plan.delivery_status, "BLOCKED")
        self.assertTrue(plan.delivery_blockers)

    def test_delivery_requires_claude_and_majority_approval(self) -> None:
        plan = build_plan(
            "robin",
            "octo/project",
            votes=(("Claude", "APPROVE"), ("Robin", "APPROVE")),
        )
        self.assertEqual(plan.delivery_status, "APPROVED")
        self.assertEqual(plan.delivery_blockers, ())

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

    def test_cli_default_plan_prints_blocked_json_and_returns_one(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["plan", "--agent", "robin", "--repo", "octo/project"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output.getvalue())["delivery_status"], "BLOCKED")

    def test_cli_approved_votes_print_approved_json_and_return_zero(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(
                [
                    "plan",
                    "--agent",
                    "robin",
                    "--repo",
                    "octo/project",
                    "--vote",
                    "Claude=APPROVE",
                    "--vote",
                    "Robin=APPROVE",
                ]
            )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.getvalue())["delivery_status"], "APPROVED")

    def test_cli_rejects_legacy_vote_with_nonzero_exit(self) -> None:
        errors = io.StringIO()
        with redirect_stderr(errors), self.assertRaises(SystemExit) as raised:
            main(
                [
                    "plan",
                    "--agent",
                    "robin",
                    "--repo",
                    "octo/project",
                    "--vote",
                    "Claude=PASS",
                ]
            )
        self.assertNotEqual(raised.exception.code, 0)
        self.assertIn("APPROVE, REJECT, or ABSTAIN", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
