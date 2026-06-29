"""The wake-engine contract.

The always-on loop feeds an engine fixed-size frames of int16 mono audio at
`sample_rate` and calls `process()` on each. `process()` returns True the instant
the keyword fires. Everything here runs forever, so keep implementations cheap —
this is the only thing the machine does until "hey odin" is heard.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence


class WakeEngine(ABC):
    sample_rate: int   # e.g. 16000
    frame_length: int  # samples expected per process() call

    @abstractmethod
    def process(self, frame: Sequence[int]) -> bool:
        """Return True iff the wake word fired on this frame."""

    def reset(self) -> None:
        """Clear internal detection state after a fire (prevents immediate re-triggering)."""

    def close(self) -> None:  # optional cleanup
        pass
