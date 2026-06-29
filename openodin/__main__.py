"""Entry point:  python -m openodin"""
from __future__ import annotations

import threading
import time
from functools import partial

from .config import config
from .listener import Listener
from .on_wake import on_wake
from .overlay import Overlay
from .tray import Tray
from .wake import build_engine


def main() -> None:
    print(f"OpenOdin v0.1 — wake engine: {config.engine}")
    engine = build_engine(config)

    overlay = Overlay()
    overlay.start()

    listener = Listener(engine, partial(on_wake, overlay=overlay))
    listener.start()

    from . import router, stt  # warm models in the background so first use is snappy
    threading.Thread(target=stt.warmup, name="odin-stt-warmup", daemon=True).start()
    threading.Thread(target=router.warmup, name="odin-llm-warmup", daemon=True).start()

    stop = threading.Event()
    tray = Tray(listener, on_quit=stop.set)
    try:
        tray.run_detached()  # tray on its own thread → main thread stays free for Ctrl+C
    except NotImplementedError:
        threading.Thread(target=tray.run, name="odin-tray", daemon=True).start()

    print('Listening for the wake word…  (tray → Quit, or Ctrl+C here, to stop)')
    try:
        while not stop.is_set():
            time.sleep(0.3)
    except KeyboardInterrupt:
        pass
    finally:
        listener.stop()
        overlay.stop()
        tray.stop()
        print("OpenOdin stopped.")


if __name__ == "__main__":
    main()
