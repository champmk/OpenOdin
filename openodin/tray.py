"""System-tray app — invisible but controllable (pause / quit / status).

Owns the Listener. The tray loop runs on its own thread (run_detached) so the
main thread stays free to catch Ctrl+C.
"""
from __future__ import annotations

from typing import Callable

import pystray
from PIL import Image, ImageDraw

from .listener import Listener


def _icon(active: bool) -> Image.Image:
    img = Image.new("RGB", (64, 64), (18, 18, 22))
    d = ImageDraw.Draw(img)
    d.ellipse((14, 14, 50, 50), fill=(90, 200, 120) if active else (110, 110, 120))  # the "eye"
    d.ellipse((27, 27, 37, 37), fill=(18, 18, 22))  # pupil
    return img


class Tray:
    def __init__(self, listener: Listener, on_quit: Callable[[], None] | None = None):
        self._listener = listener
        self._on_quit = on_quit or (lambda: None)
        self._icon = pystray.Icon(
            "OpenOdin", _icon(True), "OpenOdin — listening", menu=self._menu()
        )

    def _menu(self) -> pystray.Menu:
        return pystray.Menu(
            pystray.MenuItem(
                lambda _: "Resume listening" if self._listener.paused else "Pause listening",
                self._toggle,
            ),
            pystray.MenuItem("Quit", self._quit),
        )

    def _toggle(self, icon, _item) -> None:
        if self._listener.paused:
            self._listener.resume()
            icon.icon, icon.title = _icon(True), "OpenOdin — listening"
        else:
            self._listener.pause()
            icon.icon, icon.title = _icon(False), "OpenOdin — paused"

    def _quit(self, icon, _item) -> None:
        self._on_quit()  # main() performs the actual shutdown (listener + icon)

    def run(self) -> None:
        self._icon.run()

    def run_detached(self) -> None:
        self._icon.run_detached()

    def stop(self) -> None:
        self._icon.stop()
