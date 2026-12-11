"""Command-line interface for gh-awards."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence

from . import __version__
from .api import (
    GitHubError,
    fetch_max_repo_stars,
    fetch_merged_pull_requests,
    fetch_user,
)
from .cache import default_cache_dir
from .completions import SHELLS, script_for
from .config import load_config, resolve_token
from .data import (
    BADGES,
    Badge,
    badge_by_key,
    badge_to_dict,
    level_for,
    next_threshold,
    select_badges,
)

_TIER_NAMES = {0: "locked", 1: "bronze", 2: "silver", 3: "gold", 4: "platinum"}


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


def format_markdown_table(badges: Sequence[Badge]) -> str:
    """Render badges as a GitHub-flavoured Markdown table."""

    lines = ["| Badge | Tiers | Self-earnable |", "|---|---|---|"]
    for badge in badges:
        tiers = _format_tiers(badge) if badge.tiers else "single level"
        earnable = "yes" if badge.self_earnable else "no"
        lines.append(f"| {badge.emoji} {badge.name} | {tiers} | {earnable} |")
    return "\n".join(lines)


def cmd_list(args: argparse.Namespace) -> int:
    self_earnable = None
    if args.self_earnable:
        self_earnable = True
    elif args.needs_others:
        self_earnable = False
    badges = select_badges(
        BADGES,
        self_earnable=self_earnable,
        tiered=True if args.tiered else None,
    )
    if args.json:
        print(json.dumps([badge_to_dict(badge) for badge in badges], indent=2))
        return 0
    if args.markdown:
        print(format_markdown_table(badges))
        return 0
    for badge in badges:
        print(format_badge(badge))
        print()
    return 0


def format_progress(badge: Badge, count: int) -> str:
    """Render measured progress toward a tiered badge."""

    level = level_for(count, badge.tiers)
    status = _TIER_NAMES.get(level, f"tier {level}")
    threshold = next_threshold(count, badge.tiers)
    headline = f"{badge.emoji} {badge.name}"
    if threshold is None:
        return f"{headline}: {count} {badge.unit} \u2014 {status}, maxed"
    return (
        f"{headline}: {count}/{threshold} {badge.unit} \u2014 {status} "
        f"(next tier at {threshold})"
    )


def render_bar(count: int, target: int, width: int = 20) -> str:
    """Render a simple ASCII progress bar."""

    if target <= 0:
        filled = width
    else:
        filled = max(0, min(width, round(width * count / target)))
    return "\u2588" * filled + "\u2591" * (width - filled)


def _bar_target(count: int, badge: Badge) -> int:
    threshold = next_threshold(count, badge.tiers)
    if threshold is not None:
        return threshold
    return badge.tiers[-1] if badge.tiers else 0


def cmd_check(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    token = resolve_token(args.token, config)
    if args.cache is not None:
        ttl = float(args.cache)
    else:
        ttl = float(config.get("cache_ttl", 0) or 0)
    cache_dir = default_cache_dir() if ttl > 0 else None
    try:
        user = fetch_user(
            args.username, token=token, cache_dir=cache_dir, ttl=ttl
        )
        merged = fetch_merged_pull_requests(
            args.username, token=token, cache_dir=cache_dir, ttl=ttl
        )
        stars = fetch_max_repo_stars(
            args.username, token=token, cache_dir=cache_dir, ttl=ttl
        )
    except GitHubError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    login = user.get("login", args.username)
    public_repos = user.get("public_repos", 0)
    if args.json:
        payload = {
            "login": login,
            "public_repos": public_repos,
            "pull_shark": merged,
            "starstruck": stars,
        }
        print(json.dumps(payload, indent=2))
        return 0
    print(f"{login} \u2014 {public_repos} public repos")
    print()
    pull_shark = badge_by_key("pull-shark")
    starstruck = badge_by_key("starstruck")
    print(format_progress(pull_shark, merged))
    print("   " + render_bar(merged, _bar_target(merged, pull_shark)))
    print(format_progress(starstruck, stars))
    print("   " + render_bar(stars, _bar_target(stars, starstruck)))
    print()
    print(
        "Quickdraw, YOLO and Galaxy Brain are not exposed by the API; "
        "check them on your profile."
    )
    return 0


def cmd_completion(args: argparse.Namespace) -> int:
    print(script_for(args.shell))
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
    list_output = list_parser.add_mutually_exclusive_group()
    list_output.add_argument("--json", action="store_true", help="emit JSON")
    list_output.add_argument(
        "--markdown",
        action="store_true",
        help="emit a Markdown table",
    )
    list_parser.set_defaults(func=cmd_list)
    earner_group = list_parser.add_mutually_exclusive_group()
    earner_group.add_argument(
        "--self-earnable",
        action="store_true",
        help="only badges you can earn without other people",
    )
    earner_group.add_argument(
        "--needs-others",
        action="store_true",
        help="only badges that depend on other people",
    )
    list_parser.add_argument(
        "--tiered",
        action="store_true",
        help="only badges that have multiple tiers",
    )

    check_parser = subparsers.add_parser(
        "check",
        help="check measurable badge progress for a GitHub user",
    )
    check_parser.add_argument("username", help="GitHub username to inspect")
    check_parser.add_argument("--json", action="store_true", help="emit JSON")
    check_parser.add_argument(
        "--cache",
        type=int,
        nargs="?",
        const=300,
        metavar="SECONDS",
        help="cache API responses for SECONDS (default: 300)",
    )
    check_parser.add_argument(
        "--config",
        metavar="PATH",
        help="path to a JSON config file (default: ~/.gh-awards.json)",
    )
    check_parser.add_argument(
        "--token",
        metavar="TOKEN",
        help="GitHub token (otherwise GITHUB_TOKEN, GH_TOKEN, then the config file)",
    )
    check_parser.set_defaults(func=cmd_check)

    completion_parser = subparsers.add_parser(
        "completion",
        help="print a shell completion script",
    )
    completion_parser.add_argument("shell", choices=SHELLS, help="target shell")
    completion_parser.set_defaults(func=cmd_completion)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    _configure_output()
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
