"""Things skills can do on the machine."""
from __future__ import annotations

import subprocess


def open_in_terminal(command: str, cwd: str | None = None) -> None:
    """Open a NEW console window running `command` (stays open afterwards)."""
    subprocess.Popen(
        ["powershell", "-NoExit", "-Command", command],
        creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
        cwd=cwd or None,
    )
