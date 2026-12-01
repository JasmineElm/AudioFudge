from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Negative Audio",
    "description": "Ported effect from sample code.",
    "module": "negative_audio",
    "func": "create_negative_waveform",
    "params": [
        {"name": "threshold", "type": "float", "default": 0.2, "help": "Threshold"},
        {"name": "ratio", "type": "float", "default": 10.0, "help": "Ratio"},
        {"name": "attack_ms", "type": "int", "default": 5, "help": "Attack Ms"},
        {"name": "release_ms", "type": "int", "default": 50, "help": "Release Ms"},
    ],
}
