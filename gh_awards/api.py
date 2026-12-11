"""A tiny GitHub REST client built on the Python standard library."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Optional, Union

from . import cache

API_ROOT = "https://api.github.com"
USER_AGENT = "gh-awards"


class GitHubError(RuntimeError):
    """Raised when the GitHub API cannot satisfy a request."""


def _resolve_token(token: Optional[str]) -> Optional[str]:
    return token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def get_json(
    path: str,
    token: Optional[str] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    ttl: float = 0.0,
) -> Any:
    """Fetch and decode a GitHub REST ``path``.

    ``path`` must start with a slash, for example ``/users/octocat``. When
    ``cache_dir`` and a positive ``ttl`` are given, fresh cached responses are
    reused and successful responses are written back to the cache.
    """

    if cache_dir is not None and ttl > 0:
        cached = cache.load(path, cache_dir, ttl)
        if cached is not None:
            return cached

    request = urllib.request.Request(
        API_ROOT + path,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
        },
    )
    auth = _resolve_token(token)
    if auth:
        request.add_header("Authorization", f"Bearer {auth}")

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise GitHubError(f"not found: {path}") from None
        if error.code == 403:
            raise GitHubError(
                "GitHub API rate limit reached; set GITHUB_TOKEN to raise it"
            ) from None
        raise GitHubError(f"GitHub API error {error.code} for {path}") from None
    except urllib.error.URLError as error:
        raise GitHubError(f"network error: {error.reason}") from None

    if cache_dir is not None:
        cache.save(path, data, cache_dir)
    return data


def fetch_user(
    username: str,
    token: Optional[str] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    ttl: float = 0.0,
) -> dict:
    """Return the public profile for ``username``."""

    return get_json(f"/users/{username}", token, cache_dir, ttl)


def fetch_merged_pull_requests(
    username: str,
    token: Optional[str] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    ttl: float = 0.0,
) -> int:
    """Return how many merged pull requests ``username`` has authored."""

    data = get_json(
        f"/search/issues?q=is:pr+is:merged+author:{username}&per_page=1",
        token,
        cache_dir,
        ttl,
    )
    return int(data.get("total_count", 0))


def fetch_max_repo_stars(
    username: str,
    token: Optional[str] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    ttl: float = 0.0,
) -> int:
    """Return the star count of the user's most-starred repository.

    The list endpoint returns at most 100 repositories per page; this keeps the
    request budget small by only looking at the first page.
    """

    repos = get_json(
        f"/users/{username}/repos?per_page=100&sort=pushed",
        token,
        cache_dir,
        ttl,
    )
    if not isinstance(repos, list):
        return 0
    return max((int(repo.get("stargazers_count", 0)) for repo in repos), default=0)
