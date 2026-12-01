from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Tape Saturation",
    "description": "Ported effect from sample code.",
    "module": "tape_saturation",
    "func": "tape_saturation",
    "params": [
        {"name": "drive", "type": "float", "default": 2.0, "help": "Drive"},
        {"name": "warmth", "type": "float", "default": 0.1, "help": "Warmth"},
        {
            "name": "output_level",
            "type": "float",
            "default": 1.0,
            "help": "Output Level",
        },
    ],
}
