"""Read KEY=VALUE settings (such as ANTHROPIC_API_KEY) from a .env file into the environment."""

from __future__ import annotations

import os
from pathlib import Path


def read_env_file(path: str | os.PathLike[str]) -> dict[str, str]:
    """The KEY=VALUE settings in a .env file.

    Lines may start with "export ", blank lines and lines starting with # are skipped, and quotes
    around a value are removed.
    """
    settings = {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):]
        key, value = (part.strip() for part in line.split("=", 1))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if key:
            settings[key] = value
    return settings


def load_env_file(path: str | os.PathLike[str]) -> list[str]:
    """Set each KEY=VALUE from the file that isn't already set in the environment.

    Returns the names that were set; values are never printed or logged.
    """
    loaded = []
    for key, value in read_env_file(path).items():
        if key not in os.environ:
            os.environ[key] = value
            loaded.append(key)
    return loaded
