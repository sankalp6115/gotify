from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Sequence

from dotenv import load_dotenv

try:
    from gotify import Gotify, NotificationError
except ImportError:
    ROOT_PATH = Path(__file__).resolve().parent.parent
    if str(ROOT_PATH) not in sys.path:
        sys.path.insert(0, str(ROOT_PATH))
    from gotify import Gotify, NotificationError


LEVEL_METHODS = ("info", "success", "warning", "error")


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(description="Gotify CLI")
    parser.add_argument("-t", "--title", type=str, required=True, help="Notification title")
    parser.add_argument("-m", "--message", type=str, required=True, help="Notification message")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-p", "--priority", type=int, default=None, help="Notification priority (default: 5)")
    group.add_argument(
        "-l",
        "--level",
        choices=LEVEL_METHODS,
        help="Semantic notification level (sets prefix and priority)",
    )
    parser.add_argument("--server", type=str, default=None, help="Gotify server URL (overrides GOTIFY_SERVER)")
    parser.add_argument("--token", type=str, default=None, help="Gotify app token (overrides GOTIFY_TOKEN)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for sending a Gotify notification."""
    load_dotenv()
    args = build_parser().parse_args(argv)

    server = args.server or os.getenv("GOTIFY_SERVER")
    token = args.token or os.getenv("GOTIFY_TOKEN")

    try:
        client = Gotify(server, token)
        if args.level:
            getattr(client, args.level)(args.title, args.message)
        else:
            priority = 5 if args.priority is None else args.priority
            client.send(args.title, args.message, priority=priority)
    except NotificationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
