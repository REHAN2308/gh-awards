"""A tiny on-disk cache for GitHub API responses.

The cache is intentionally simple: one JSON file per request path, keyed by a
hash of the path. Entries older than a caller-supplied TTL are ignored.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Optional, Union


def default_cache_dir() -> Path:
    """Return the per-user cache directory for gh-awards."""

    xdg = os.environ.get("XDG_CACHE_HOME")
    if xdg:
        return Path(xdg) / "gh-awards"
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return Path(local) / "gh-awards" / "cache"
    return Path(os.path.expanduser("~/.cache")) / "gh-awards"


def _entry_path(key: str, cache_dir: Union[str, Path]) -> Path:
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return Path(cache_dir) / f"{digest}.json"


def load(
    key: str,
    cache_dir: Union[str, Path],
    ttl: float,
) -> Optional[Any]:
    """Return the cached value for ``key`` if it is younger than ``ttl``."""

    entry = _entry_path(key, cache_dir)
    try:
        age = time.time() - entry.stat().st_mtime
    except OSError:
        return None
    if age > ttl:
        return None
    try:
        with entry.open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def save(key: str, value: Any, cache_dir: Union[str, Path]) -> None:
    """Write ``value`` to the cache, creating the directory if needed."""

    directory = Path(cache_dir)
    directory.mkdir(parents=True, exist_ok=True)
    entry = _entry_path(key, directory)
    temporary = entry.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(value, handle)
    temporary.replace(entry)


def clear(cache_dir: Union[str, Path]) -> int:
    """Delete every cache entry and return how many files were removed."""

    directory = Path(cache_dir)
    removed = 0
    if not directory.is_dir():
        return removed
    for entry in directory.glob("*.json"):
        try:
            entry.unlink()
            removed += 1
        except OSError:
            pass
    return removed
