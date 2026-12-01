from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Auto Tune",
    "description": "Ported effect from sample code.",
    "module": "auto_tune",
    "func": "autotune",
    "params": [
        {
            "name": "scale",
            "type": "choice",
            "choices": ["chromatic", "major", "minor"],
            "default": "chromatic",
            "help": "Pitch scale",
        },
        {
            "name": "depth",
            "type": "envelope",
            "default": 1.0,
            "help": "Correction strength (0-1)",
        },
        {
            "name": "correction_window",
            "type": "int",
            "default": 20,
            "help": "Frames per correction block",
        },
    ],
}
