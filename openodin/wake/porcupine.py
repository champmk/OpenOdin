"""Picovoice Porcupine wake engine — the default.

Generate a custom "Hey Odin" keyword at https://console.picovoice.ai/ (Platform:
Windows), drop the .ppn in assets/, and point ODIN_PORCUPINE_KEYWORD at it.
Runs at a few percent of one core and never transcribes — it only watches for
the keyword pattern.
"""
from __future__ import annotations

from typing import Sequence

import pvporcupine

from .base import WakeEngine


class PorcupineEngine(WakeEngine):
    def __init__(self, access_key: str, keyword_path: str, sensitivity: float = 0.6):
        if not access_key:
            raise RuntimeError(
                "PICOVOICE_ACCESS_KEY is missing. Get a free key at "
                "https://console.picovoice.ai/ and put it in .env (see README)."
            )
        self._pp = pvporcupine.create(
            access_key=access_key,
            keyword_paths=[keyword_path],
            sensitivities=[sensitivity],
        )
        self.sample_rate = self._pp.sample_rate      # 16000
        self.frame_length = self._pp.frame_length    # 512

    def process(self, frame: Sequence[int]) -> bool:
        return self._pp.process(frame) >= 0

    def close(self) -> None:
        self._pp.delete()
