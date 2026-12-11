"""Loading of the optional gh-awards JSON configuration file.

The config file lets users set defaults without repeating command-line flags.
It is deliberately small and forgiving: a missing or malformed file simply
yields an empty mapping.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional, Union


def default_config_path() -> Path:
    """Return the default config location, honouring GH_AWARDS_CONFIG."""

    override = os.environ.get("GH_AWARDS_CONFIG")
    if override:
        return Path(override)
    return Path(os.path.expanduser("~")) / ".gh-awards.json"


def load_config(path: Optional[Union[str, Path]] = None) -> dict:
    """Load the config file at ``path`` (or the default location).

    Returns an empty dict if the file does not exist, cannot be read, or does
    not contain a JSON object.
    """

    target = Path(path) if path is not None else default_config_path()
    try:
        with target.open(encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get(config: dict, key: str, default: Any = None) -> Any:
    """Return ``config[key]`` or ``default`` when the key is absent."""

    return config.get(key, default)


def resolve_token(
    cli_token: Optional[str] = None,
    config: Optional[dict] = None,
    environ: Optional[dict] = None,
) -> Optional[str]:
    """Resolve a GitHub token using a documented precedence order.

    Order: explicit CLI value, then ``GITHUB_TOKEN``/``GH_TOKEN`` from the
    environment, then the ``token`` key from the config file.
    """

    if cli_token:
        return cli_token
    environ = environ or os.environ
    env_token = environ.get("GITHUB_TOKEN") or environ.get("GH_TOKEN")
    if env_token:
        return env_token
    if config:
        return config.get("token")
    return None
