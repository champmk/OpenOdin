"""Local speech-to-text (faster-whisper). Lazy-loaded, and warmed in the
background at startup so the first command isn't slow."""
from __future__ import annotations

import threading

import numpy as np

from .config import config

_model = None
_lock = threading.Lock()


def _get_model():
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from faster_whisper import WhisperModel
                _model = WhisperModel(config.stt_model, device="cpu", compute_type="int8")
    return _model


def warmup() -> None:
    """Load (and on first run, download) the model up front. Never crashes startup."""
    try:
        _get_model()
    except Exception as e:
        print(f"[stt] warmup failed: {e}\n      run: pip install -r requirements.txt")


def transcribe(audio: np.ndarray) -> str:
    segments, _ = _get_model().transcribe(audio, language="en", beam_size=1, vad_filter=True)
    return " ".join(s.text for s in segments).strip().lower()
