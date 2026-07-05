import os
from datetime import datetime
from typing import Optional

import click

_LOG_FILE = None


def set_log_file(path: str):
    global _LOG_FILE
    _LOG_FILE = path
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)


def get_log_file() -> Optional[str]:
    return _LOG_FILE


def echo(message=None, file=None, nl=True, err=False, color=None, **kwargs):
    """
    Drop-in replacement for click.echo that also appends to the global log file.
    """
    click.echo(message=message, file=file, nl=nl, err=err, color=color, **kwargs)

    if _LOG_FILE and message is not None:
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            level = "ERROR" if err else "INFO"
            with open(_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {message}\n")
        except Exception:
            pass  # Fail silently for log file write errors to not disrupt CLI
