"""Voice skills — the tools the assistant can run.

Selection is done by the LLM router (router.py) from each skill's `description`.
`triggers` is only a keyword fallback for when the LLM is unavailable. Add a skill
by appending to SKILLS (these become MCP servers later).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from .actions import open_in_terminal
from .config import config


@dataclass
class Skill:
    name: str
    description: str          # what it does / when to use it (the router reads this)
    triggers: Sequence[str]   # keyword fallback only (used if the LLM is down)
    run: Callable[[], None]


SKILLS: list[Skill] = [
    Skill(
        name="claude-code",
        description=(
            "Open Claude Code, the AI coding CLI, in a new terminal window. "
            "Use for requests like 'open claude code', 'launch claude', "
            "'start claude in the terminal', or 'fire up the coding assistant'."
        ),
        triggers=["claude", "cloud", "claud", "clawed", "clyde", "clode", "klaud"],
        run=lambda: open_in_terminal(config.claude_cmd, cwd=config.claude_cwd),
    ),
]


def by_name(name: str) -> "Skill | None":
    for skill in SKILLS:
        if skill.name == name:
            return skill
    return None


def handle(transcript: str) -> "Skill | None":
    """Keyword fallback — used only when the LLM router is unavailable."""
    for skill in SKILLS:
        if any(t in transcript for t in skill.triggers):
            return skill
    return None
