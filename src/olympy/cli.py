"""Command-line interface for creating Olympy agent plans."""

import argparse
from dataclasses import asdict
import json
from typing import Sequence

from olympy import AGENT_NAMES
from olympy.runtime import build_plan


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
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return its exit code."""
    args = _build_parser().parse_args(argv)
    if args.command == "plan":
        plan = build_plan(args.agent, args.repo, approve_write=args.approve_write)
        print(json.dumps(asdict(plan), indent=2))
        return 0
    return 2
