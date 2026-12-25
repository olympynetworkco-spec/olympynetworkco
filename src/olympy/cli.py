"""Command-line interface for creating Olympy agent plans."""

import argparse
from dataclasses import asdict
import json
from typing import Sequence

from olympy import AGENT_NAMES
from olympy.runtime import build_plan
from olympy.swarm import parse_verdict


def _parse_vote_argument(value: str) -> tuple[str, str]:
    agent, separator, verdict = value.partition("=")
    if not separator or not agent.strip() or not verdict.strip():
        raise argparse.ArgumentTypeError("vote must have the form AGENT=VERDICT")
    try:
        parsed_verdict = parse_verdict(verdict)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    return agent.strip(), parsed_verdict.value


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="olympy")
    subparsers = parser.add_subparsers(dest="command", required=True)
    plan_parser = subparsers.add_parser("plan", help="draft an agent run plan")
    plan_parser.add_argument("--agent", choices=AGENT_NAMES, required=True)
    plan_parser.add_argument("--repo", required=True, metavar="owner/name")
    plan_parser.add_argument(
        "--approve-write",
        action="store_true",
        help="record explicit user approval for proposed writes",
    )
    plan_parser.add_argument(
        "--vote",
        action="append",
        type=_parse_vote_argument,
        default=[],
        metavar="AGENT=VERDICT",
        help="record an agent vote (repeatable)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return its exit code."""
    args = _build_parser().parse_args(argv)
    if args.command == "plan":
        try:
            plan = build_plan(
                args.agent,
                args.repo,
                approve_write=args.approve_write,
                votes=args.vote,
            )
        except ValueError as exc:
            _build_parser().error(str(exc))
        print(json.dumps(asdict(plan), indent=2))
        return 0 if plan.delivery_status == "APPROVED" else 1
    return 2
