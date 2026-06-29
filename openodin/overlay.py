"""A small floating 'island' overlay.

Pops in smoothly when listening, shows a spinner while a command runs, then
animates out. Runs its own tkinter event loop on a dedicated thread; other
threads drive it via thread-safe calls (listening / loading / hide). Pure stdlib
— no extra dependency. Degrades to a silent no-op if a GUI can't be created.
"""
from __future__ import annotations

import math
import queue
import threading

_W, _H = 300, 60          # island size (px)
_MARGIN_TOP = 26          # gap from the top of the screen
_TRANSPARENT = "#0a0b0d"  # this exact colour is knocked out → transparent (Windows)
_PILL = "#16171c"
_BORDER = "#2a2c33"
_ACCENT = "#4ade80"       # listening (green)
_LOAD = "#60a5fa"         # loading (blue)
_TEXT = "#e6e7ea"


def _ease_out_back(t: float) -> float:
    c1, c3 = 1.70158, 2.70158
    t -= 1
    return 1 + c3 * t ** 3 + c1 * t ** 2


def _ease_out(t: float) -> float:
    return 1 - (1 - t) ** 3


def _round_rect(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


class Overlay:
    def __init__(self):
        self._q: "queue.Queue" = queue.Queue()
        self._thread = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="odin-overlay", daemon=True)
        self._thread.start()

    # --- thread-safe public API ------------------------------------------
    def listening(self) -> None: self._q.put(("state", "listening"))
    def loading(self) -> None:   self._q.put(("state", "loading"))
    def hide(self) -> None:      self._q.put(("hide", None))
    def stop(self) -> None:      self._q.put(("stop", None))

    # --- everything below runs on the overlay's own thread ---------------
    def _run(self) -> None:
        try:
            import tkinter as tk
            self.root = tk.Tk()
            self.root.overrideredirect(True)
            self.root.attributes("-topmost", True)
            self.root.attributes("-alpha", 0.0)
            try:
                self.root.attributes("-transparentcolor", _TRANSPARENT)
            except Exception:
                pass
            self.root.config(bg=_TRANSPARENT)
            self._x = (self.root.winfo_screenwidth() - _W) // 2
            self._y = _MARGIN_TOP
            self.root.geometry(f"{_W}x{_H}+{self._x}+{self._y}")
            self.canvas = tk.Canvas(self.root, width=_W, height=_H, bg=_TRANSPARENT,
                                    highlightthickness=0)
            self.canvas.pack()
            self._visible = False
            self._state = "listening"
            self._phase = 0.0
            self._anim = None
            self.root.withdraw()
            self._draw()
            self.root.after(33, self._tick)
            self.root.after(33, self._poll)
            self.root.mainloop()
        except Exception:
            return  # no GUI available → no-op

    def _poll(self) -> None:
        try:
            while True:
                kind, arg = self._q.get_nowait()
                if kind == "state":
                    self._state = arg
                    self._show()
                elif kind == "hide":
                    self._animate_out()
                elif kind == "stop":
                    self.root.destroy()
                    return
        except queue.Empty:
            pass
        self.root.after(33, self._poll)

    def _show(self) -> None:
        self.root.deiconify()
        if not self._visible:
            self._visible = True
            self._tween(260, 0.0, 0.97, self._y - 22, self._y, _ease_out_back)
        self._draw()

    def _animate_out(self) -> None:
        if not self._visible:
            return

        def done():
            self._visible = False
            self.root.withdraw()

        a0 = float(self.root.attributes("-alpha"))
        self._tween(190, a0, 0.0, self._y, self._y - 16, _ease_out, done)

    def _tween(self, dur, a0, a1, y0, y1, ease, on_done=None) -> None:
        token = object()
        self._anim = token
        steps = max(1, dur // 16)
        n = {"i": 0}

        def step():
            if self._anim is not token:
                return
            n["i"] += 1
            t = min(1.0, n["i"] / steps)
            e = ease(t)
            self.root.attributes("-alpha", max(0.0, min(1.0, a0 + (a1 - a0) * e)))
            self.root.geometry(f"{_W}x{_H}+{self._x}+{int(y0 + (y1 - y0) * e)}")
            if t < 1.0:
                self.root.after(16, step)
            elif on_done:
                on_done()

        step()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.13) % (2 * math.pi)
        if self._visible:
            self._draw()
        self.root.after(33, self._tick)

    def _draw(self) -> None:
        c = self.canvas
        c.delete("all")
        _round_rect(c, 2, 2, _W - 2, _H - 2, 18, fill=_PILL, outline=_BORDER)
        cx, cy = 34, _H // 2
        if self._state == "loading":
            start = math.degrees(self._phase) % 360
            c.create_arc(cx - 11, cy - 11, cx + 11, cy + 11, start=start, extent=270,
                         style="arc", outline=_LOAD, width=3)
            label = "Working…"
        else:
            r = 7 + 2.2 * (0.5 + 0.5 * math.sin(self._phase))
            c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=_ACCENT, outline="")
            label = "Listening…"
        c.create_text(58, cy, text=label, anchor="w", fill=_TEXT, font=("Segoe UI", 12))
