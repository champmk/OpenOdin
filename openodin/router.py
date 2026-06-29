"""LLM intent router — pick a skill from a free-form transcript using a small
local model via Ollama. Understands paraphrasing, context, and STT mishearings.
Falls back to keyword triggers if Ollama is unreachable.

Why Ollama: auto-detects the GPU (Blackwell / RTX 50-series, zero setup), runs
headless as a background service, trivial model management. Swap models with
ODIN_LLM_MODEL. Thinking is disabled so reasoning models (Qwen3 etc.) route fast.
"""
from __future__ import annotations

import json

from . import skills
from .config import config

_SYSTEM = (
    "You are the intent router for a voice assistant. Given a spoken command and a "
    "list of tools, choose the ONE tool that best matches the user's intent, or "
    "'none' if nothing fits. Match meaning, not exact words — speech-to-text often "
    "mishears (e.g. 'cloud' may mean 'claude'). Respond with JSON only."
)


def _schema() -> dict:
    names = [s.name for s in skills.SKILLS] + ["none"]
    return {
        "type": "object",
        "properties": {"skill": {"type": "string", "enum": names}},
        "required": ["skill"],
    }


def _client():
    from ollama import Client
    return Client(host=config.llm_url)


def _chat(messages, fmt=None, npredict=None):
    options = {"temperature": 0}
    if npredict:
        options["num_predict"] = npredict
    kwargs = dict(model=config.llm_model, messages=messages, keep_alive="30m",
                  think=False, options=options)
    if fmt is not None:
        kwargs["format"] = fmt
    client = _client()
    try:
        return client.chat(**kwargs)
    except TypeError:           # older ollama client without `think`
        kwargs.pop("think", None)
        return client.chat(**kwargs)


def warmup() -> None:
    """Load the model into VRAM at startup so the first route is instant."""
    if not config.llm_enabled:
        return
    try:
        _chat([{"role": "user", "content": "ok"}], npredict=1)
    except Exception as e:
        print(
            f"[router] LLM warmup failed: {e}\n"
            f"         Is Ollama running and is '{config.llm_model}' pulled?"
            f"  — using keyword fallback until it's up."
        )


def route(transcript: str) -> "skills.Skill | None":
    """Return the matched Skill (or None). LLM first; keyword fallback on error."""
    if config.llm_enabled:
        catalog = "\n".join(f"- {s.name}: {s.description}" for s in skills.SKILLS)
        user = f'Tools:\n{catalog}\n\nCommand: "{transcript}"\nWhich tool?'
        try:
            resp = _chat(
                [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": user}],
                fmt=_schema(),
            )
            name = (json.loads(resp["message"]["content"]).get("skill") or "none").strip().lower()
            return skills.by_name(name)
        except Exception as e:
            print(f"[router] LLM error ({e}); using keyword fallback.")
    return skills.handle(transcript)
