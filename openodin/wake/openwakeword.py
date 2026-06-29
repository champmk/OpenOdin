"""openWakeWord wake engine — the default.

Ships a pretrained "hey_jarvis" model: instant, free, no account, fully local.
Prefer your own phrase (e.g. "hey odin")? Train a custom model (synthetic speech
via Piper + their Colab notebook) and point ODIN_OWW_MODEL at the resulting .onnx.

First run downloads the base/embedding + bundled models once:
    python -c "import openwakeword.utils as u; u.download_models()"
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
from openwakeword.model import Model

from .base import WakeEngine


class OpenWakeWordEngine(WakeEngine):
    sample_rate = 16000
    frame_length = 1280  # 80 ms @ 16 kHz — openWakeWord's prediction window

    def __init__(self, model: str = "hey_jarvis", threshold: float = 0.5):
        # `model` is a bundled openWakeWord name ("hey_jarvis") or a path to a custom .onnx
        self._model = Model(wakeword_models=[model], inference_framework="onnx")
        self._key = next(iter(self._model.models.keys()))
        self._threshold = threshold

    def process(self, frame: Sequence[int]) -> bool:
        scores = self._model.predict(np.asarray(frame, dtype=np.int16))
        return scores[self._key] >= self._threshold

    def reset(self) -> None:
        # clear the prediction buffer so a just-detected score doesn't linger
        if hasattr(self._model, "reset"):
            self._model.reset()
