"""Runtime configuration, loaded from environment / .env."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _resolve(p: str) -> str:
    """Allow keyword/model paths to be given relative to the project root."""
    path = Path(p)
    return str(path if path.is_absolute() else ROOT / path)


def _model_ref(p: str) -> str:
    """openWakeWord arg: resolve file paths against the project root; leave bare
    bundled model names untouched."""
    looks_like_path = ("/" in p) or ("\\" in p) or p.endswith((".onnx", ".tflite"))
    return _resolve(p) if looks_like_path else p


@dataclass(frozen=True)
class Config:
    engine: str = os.getenv("ODIN_WAKE_ENGINE", "openwakeword").strip().lower()
    sensitivity: float = float(os.getenv("ODIN_SENSITIVITY", "0.5"))

    # porcupine
    access_key: str = os.getenv("PICOVOICE_ACCESS_KEY", "").strip()
    keyword_path: str = _resolve(os.getenv("ODIN_PORCUPINE_KEYWORD", "assets/Hey-Odin.ppn"))

    # openwakeword — default engine. "hey_jarvis" is a pretrained model (instant,
    # no account). Train a custom "hey odin" .onnx and point ODIN_OWW_MODEL at it.
    oww_model: str = _model_ref(os.getenv("ODIN_OWW_MODEL", "hey_jarvis").strip())

    # v0.2 — speech-to-text + skills
    stt_model: str = os.getenv("ODIN_STT_MODEL", "base").strip()
    claude_cmd: str = os.getenv("ODIN_CLAUDE_CMD", "claude -c --dangerously-skip-permissions")
    claude_cwd: str = os.getenv("ODIN_CLAUDE_CWD", str(Path.home()))

    # v0.2 — local LLM intent router (Ollama)
    llm_enabled: bool = os.getenv("ODIN_LLM_ENABLED", "1").strip().lower() not in ("0", "false", "no", "")
    llm_model: str = os.getenv("ODIN_LLM_MODEL", "qwen3:8b").strip()
    llm_url: str = os.getenv("ODIN_LLM_URL", "http://localhost:11434").strip()

    root: Path = ROOT


config = Config()
