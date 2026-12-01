from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Glitch",
    "description": "Ported effect from sample code.",
    "module": "glitch",
    "func": "glitch_machine",
    "params": [
        {
            "name": "n_segments",
            "type": "int",
            "default": 32,
            "help": "Number of segments",
        },
        {
            "name": "intensity",
            "type": "float",
            "default": 0.5,
            "help": "Fraction of segments to glitch",
        },
        {
            "name": "loop_length",
            "type": "float",
            "default": 2.0,
            "help": "Duration of output loop in seconds",
        },
    ],
}
