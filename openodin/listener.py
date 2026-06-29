"""The always-on ear: mic -> wake engine -> on_wake().

This is the only thing running 24/7, so it's deliberately tiny: capture one
frame, hand it to the wake engine, repeat. Nothing heavier (VAD, STT, LLM, TTS)
exists until the keyword fires. Runs on its own daemon thread; supports pause
(tray "mute") and clean shutdown.
"""
from __future__ import annotations

import struct
import threading
import time
from typing import Callable

# Ignore re-fires for this long after a detection — a single wake word scores
# high for several consecutive frames, so without this one "hey jarvis" would
# trigger a burst of callbacks.
_COOLDOWN_S = 1.5

import sounddevice as sd

from .wake.base import WakeEngine


class Listener:
    def __init__(self, engine: WakeEngine, on_wake: Callable[..., None]):
        self._engine = engine
        self._on_wake = on_wake
        self._paused = threading.Event()  # set == paused (mic still open, frames ignored)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="odin-listener", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        fl = self._engine.frame_length
        sr = self._engine.sample_rate
        unpack = struct.Struct(f"<{fl}h").unpack_from
        last_fire = 0.0
        with sd.RawInputStream(samplerate=sr, channels=1, dtype="int16", blocksize=fl) as stream:
            while not self._stop.is_set():
                data, _ = stream.read(fl)
                if self._paused.is_set():
                    continue
                if self._engine.process(unpack(data)):
                    now = time.monotonic()
                    if now - last_fire < _COOLDOWN_S:
                        continue
                    last_fire = now
                    self._engine.reset()   # clear engine state so it doesn't re-fire
                    self._on_wake(stream, sr)   # capture + handle the command on this thread

    def pause(self) -> None:
        self._paused.set()

    def resume(self) -> None:
        self._paused.clear()

    @property
    def paused(self) -> bool:
        return self._paused.is_set()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        self._engine.close()
