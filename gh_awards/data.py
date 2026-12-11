"""Static reference data for GitHub achievement badges.

The requirements here are a best-effort summary of GitHub's public
documentation. GitHub may change thresholds or retire badges at any time, so
treat this module as a starting point rather than an authority.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Badge:
    """A single GitHub achievement badge."""

    key: str
    name: str
    emoji: str
    description: str
    tiers: tuple[int, ...] = ()
    unit: str = ""
    self_earnable: bool = True


BADGES: tuple[Badge, ...] = (
    Badge(
        key="quickdraw",
        name="Quickdraw",
        emoji="\u26a1",
        description="Close an issue or pull request within five minutes of opening it.",
    ),
    Badge(
        key="yolo",
        name="YOLO",
        emoji="\U0001f3b2",
        description="Merge a pull request without a review.",
    ),
    Badge(
        key="pull-shark",
        name="Pull Shark",
        emoji="\U0001f988",
        description="Get pull requests merged.",
        tiers=(2, 16, 128, 1024),
        unit="merged PRs",
    ),
    Badge(
        key="pair-extraordinaire",
        name="Pair Extraordinaire",
        emoji="\U0001f91d",
        description="Co-author commits on merged pull requests.",
        tiers=(1, 10, 24, 48),
        unit="co-authored merged PRs",
    ),
    Badge(
        key="starstruck",
        name="Starstruck",
        emoji="\u2b50",
        description="Receive stars on a repository you own.",
        tiers=(16, 128, 512, 4096),
        unit="stars",
        self_earnable=False,
    ),
    Badge(
        key="galaxy-brain",
        name="Galaxy Brain",
        emoji="\U0001f9e0",
        description="Have answers accepted in GitHub Discussions.",
        tiers=(2, 8, 16, 32),
        unit="accepted answers",
        self_earnable=False,
    ),
    Badge(
        key="public-sponsor",
        name="Public Sponsor",
        emoji="\U0001f496",
        description="Sponsor a contributor through GitHub Sponsors.",
        self_earnable=False,
    ),
    Badge(
        key="arctic-code-vault",
        name="Arctic Code Vault Contributor",
        emoji="\u2744\ufe0f",
        description="Contribute to a repository archived in the 2020 Arctic Code Vault.",
        self_earnable=False,
    ),
)

_BY_KEY = {badge.key: badge for badge in BADGES}


def badge_by_key(key: str) -> Badge:
    """Return the badge with ``key``.

    Raises:
        KeyError: if no badge uses that key.
    """

    try:
        return _BY_KEY[key]
    except KeyError:
        raise KeyError(f"unknown badge: {key!r}") from None


def level_for(count: int, tiers: tuple[int, ...]) -> int:
    """Return the 1-based tier reached for ``count``, or 0 if none."""

    level = 0
    for index, threshold in enumerate(tiers, start=1):
        if count >= threshold:
            level = index
        else:
            break
    return level


def next_threshold(count: int, tiers: tuple[int, ...]) -> int | None:
    """Return the next tier threshold above ``count``, if any."""

    for threshold in tiers:
        if count < threshold:
            return threshold
    return None


def badge_to_dict(badge: Badge) -> dict:
    """Return a JSON-serialisable representation of ``badge``."""

    return {
        "key": badge.key,
        "name": badge.name,
        "emoji": badge.emoji,
        "description": badge.description,
        "tiers": list(badge.tiers),
        "unit": badge.unit,
        "self_earnable": badge.self_earnable,
    }


def select_badges(
    badges: tuple[Badge, ...],
    self_earnable: bool | None = None,
    tiered: bool | None = None,
) -> list[Badge]:
    """Filter ``badges`` by earner and tier characteristics.

    ``None`` for either argument means "do not filter on this field".
    """

    result = list(badges)
    if self_earnable is not None:
        result = [badge for badge in result if badge.self_earnable == self_earnable]
    if tiered is not None:
        result = [badge for badge in result if bool(badge.tiers) == tiered]
    return result
