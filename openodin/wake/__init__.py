"""Wake-engine factory — pick the engine from config, hide the import cost."""
from __future__ import annotations

from ..config import Config
from .base import WakeEngine


def build_engine(cfg: Config) -> WakeEngine:
    if cfg.engine == "porcupine":
        from .porcupine import PorcupineEngine
        return PorcupineEngine(cfg.access_key, cfg.keyword_path, cfg.sensitivity)

    if cfg.engine == "openwakeword":
        from .openwakeword import OpenWakeWordEngine
        # higher sensitivity -> lower score threshold
        return OpenWakeWordEngine(cfg.oww_model, threshold=max(0.3, 1.0 - cfg.sensitivity))

    raise ValueError(
        f"Unknown ODIN_WAKE_ENGINE={cfg.engine!r} — use 'porcupine' or 'openwakeword'."
    )
