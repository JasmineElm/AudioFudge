from __future__ import annotations

from contextlib import suppress
from datetime import datetime
from pathlib import Path

import click

_LOG_FILE = None


def set_log_file(path: str):
    global _LOG_FILE
    _LOG_FILE = path
    if path:
        Path(path).resolve().parent.mkdir(parents=True, exist_ok=True)


def get_log_file() -> str | None:
    return _LOG_FILE


def echo(message=None, file=None, nl=True, err=False, color=None, **kwargs):
    """
    Drop-in replacement for click.echo that also appends to the global log file.
    """
    click.echo(message=message, file=file, nl=nl, err=err, color=color, **kwargs)

    if _LOG_FILE and message is not None:
        with suppress(OSError):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            level = "ERROR" if err else "INFO"
            with Path(_LOG_FILE).open("a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {message}\n")
