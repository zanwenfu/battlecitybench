"""What the launcher page needs to know before a game: which API keys a run would find (names and
where they come from, never values), whether the provider libraries are installed and new enough,
and the models it can offer with their prices.

    python -m battle_city_bench.llm.setup_info [EXTRA_KEY_NAME ...]     # prints JSON
"""

from __future__ import annotations

import json
import os
import platform
import re
import sys
from importlib import metadata
from pathlib import Path
from typing import Any, Iterable, Mapping

from ..envfile import read_env_file
from .pricing import CATALOG, PRICES

REPO_ROOT = Path(__file__).resolve().parents[3]
KEY_NAMES = ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_WORKSPACE_ID", "OPENAI_API_KEY"]
# The `llm` extra in python/pyproject.toml.
MIN_VERSIONS = {"anthropic": (2, 3), "openai": (1, 40)}
KEY_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def key_sources(names: Iterable[str], env_files: Iterable[Path], environ: Mapping[str, str]) -> dict[str, str | None]:
    """Where a run would get each key: "shell", ".env", or None (missing or empty).

    Mirrors run.py: real environment variables win, then the first .env file that sets the name.
    """
    files: dict[str, str] = {}
    for path in env_files:
        if path.is_file():
            for key, value in read_env_file(path).items():
                files.setdefault(key, value)
    sources: dict[str, str | None] = {}
    for name in names:
        if name in environ:
            sources[name] = "shell" if environ[name] else None
        else:
            sources[name] = ".env" if files.get(name) else None
    return sources


def _package(name: str) -> dict[str, Any]:
    try:
        version = metadata.version(name)
    except metadata.PackageNotFoundError:
        version = None
    parts = tuple(int(p) for p in re.findall(r"\d+", version or "")[:2])
    minimum = MIN_VERSIONS[name]
    return {"version": version, "minimum": ".".join(map(str, minimum)), "ok": version is not None and parts >= minimum}


def setup_info(extra_keys: Iterable[str] = ()) -> dict[str, Any]:
    names = list(dict.fromkeys([*KEY_NAMES, *(k for k in extra_keys if KEY_NAME.fullmatch(k))]))
    env_files = list(dict.fromkeys([Path.cwd() / ".env", REPO_ROOT / ".env"]))
    return {
        "python": platform.python_version(),
        "packages": {name: _package(name) for name in MIN_VERSIONS},
        "keys": key_sources(names, env_files, os.environ),
        "envFile": (REPO_ROOT / ".env").is_file(),
        # An `ant auth login` profile: the Anthropic SDK falls back to it when no key is set.
        "anthropicSavedLogin": (Path.home() / ".config" / "anthropic").exists(),
        "models": [{**entry, "price": PRICES.get(entry["model"])} for entry in CATALOG],
    }


if __name__ == "__main__":
    print(json.dumps(setup_info(sys.argv[1:])))
