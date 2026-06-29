"""Capture the spoken command after the wake word.

Reads from the listener's live mic stream, auto-calibrates the noise floor, and
records until you stop talking (or a hard cap). Returns float32 audio @ the
stream's sample rate, ready for STT.
"""
from __future__ import annotations

import numpy as np

_CHUNK_MS = 50
_CALIBRATE_MS = 150       # estimate ambient noise from the first moments
_SILENCE_MS = 800         # stop after this much trailing silence
_MAX_MS = 6000            # hard cap so it never hangs
_START_TIMEOUT_MS = 2500  # give up waiting if no speech ever starts


def _rms(x: np.ndarray) -> float:
    if x.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(x.astype(np.float32) ** 2)))


def capture_command(stream, samplerate: int) -> np.ndarray:
    chunk = max(1, int(samplerate * _CHUNK_MS / 1000))
    buf: list[bytes] = []

    # 1) calibrate the noise floor — keep this audio too (it's the very start)
    ambient = []
    for _ in range(max(1, _CALIBRATE_MS // _CHUNK_MS)):
        data, _ = stream.read(chunk)
        b = bytes(data)
        buf.append(b)
        ambient.append(_rms(np.frombuffer(b, dtype=np.int16)))
    threshold = max(180.0, (sum(ambient) / len(ambient)) * 3.0)

    # 2) record until trailing silence / max cap
    started = False
    silent_for = 0
    elapsed = _CALIBRATE_MS
    while elapsed < _MAX_MS:
        data, _ = stream.read(chunk)
        b = bytes(data)
        buf.append(b)
        elapsed += _CHUNK_MS
        loud = _rms(np.frombuffer(b, dtype=np.int16)) >= threshold
        if loud:
            started, silent_for = True, 0
        else:
            silent_for += _CHUNK_MS
        if started and silent_for >= _SILENCE_MS:
            break
        if not started and elapsed >= _START_TIMEOUT_MS:
            break

    return np.frombuffer(b"".join(buf), dtype=np.int16).astype(np.float32) / 32768.0
