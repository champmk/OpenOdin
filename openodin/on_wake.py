"""What happens when the wake word is heard: show the island, capture the
command, transcribe it, route it through the local LLM, run the skill, then
animate the island out."""
from __future__ import annotations

import time

from . import capture, router, stt


def _beep(ok: bool) -> None:
    try:
        import winsound
        winsound.Beep(880 if ok else 300, 120)
    except Exception:
        pass


def on_wake(stream, samplerate: int, overlay=None) -> None:
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] 🟢 wake word — listening for your command…")
    if overlay:
        overlay.listening()
    _beep(True)

    audio = capture.capture_command(stream, samplerate)
    if overlay:
        overlay.loading()
    text = stt.transcribe(audio)

    if not text:
        print(f"[{ts}] …didn't catch anything.")
        if overlay:
            overlay.hide()
        _beep(False)
        return

    print(f'[{ts}] 🗣  heard: "{text}"')
    skill = router.route(text)
    if skill:
        print(f"[{ts}] ⚡ {skill.name}")
        skill.run()
        _beep(True)
    else:
        print(f"[{ts}] 🤷 no command matched")
        _beep(False)

    if overlay:
        overlay.hide()
