"""LLM players for the Battle City environment. See docs/llm-harness.md.

Run a game with: python -m battle_city_bench.llm.run --help
"""

from .claude import ClaudePlayer, Decision
from .config import RunSettings, load_settings
from .openai_compat import OpenAIPlayer
from .players import PlayerSpec, make_player
from .prompt import build_rules, render_turn

__all__ = [
    "ClaudePlayer",
    "Decision",
    "OpenAIPlayer",
    "PlayerSpec",
    "RunSettings",
    "build_rules",
    "load_settings",
    "make_player",
    "render_turn",
]
