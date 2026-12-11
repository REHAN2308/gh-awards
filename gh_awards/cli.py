"""Command-line interface for gh-awards."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from . import __version__
from .data import BADGES, Badge


def _configure_output() -> None:
    """Make stdout/stderr tolerate emoji on narrow consoles.

    Windows terminals often default to a legacy code page (for example
    ``cp1252``) that cannot encode the badge emoji. Reconfiguring to UTF-8 with
    ``errors="replace"`` keeps the command from crashing on such terminals.
    """

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            # Stream does not support reconfiguration; leave it alone.
            pass


def _format_tiers(badge: Badge) -> str:
    if not badge.tiers:
        return "\u2014"
    return " / ".join(str(threshold) for threshold in badge.tiers)


def format_badge(badge: Badge) -> str:
    """Render a single badge as a human-readable block."""

    lines = [f"{badge.emoji} {badge.name}", f"   {badge.description}"]
    if badge.tiers:
        lines.append(f"   tiers ({badge.unit}): {_format_tiers(badge)}")
    else:
        lines.append("   tiers: single level")
    if not badge.self_earnable:
        lines.append("   note: depends on other people or a discontinued program")
    return "\n".join(lines)


def cmd_list(args: argparse.Namespace) -> int:
    for badge in BADGES:
        print(format_badge(badge))
        print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gh-awards",
        description="Track GitHub achievement badges.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="list every badge and its tiers")
    list_parser.set_defaults(func=cmd_list)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    _configure_output()
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
