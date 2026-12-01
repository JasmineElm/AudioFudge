from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Pitch Flutter",
    "description": "Ported effect from sample code.",
    "module": "pitch_flutter",
    "func": "flutter",
    "params": [
        {"name": "base_rate", "type": "float", "default": 5.0, "help": "Base Rate"},
        {"name": "rate_diff", "type": "float", "default": 1.0, "help": "Rate Diff"},
        {"name": "depth", "type": "float", "default": 0.05, "help": "Depth"},
    ],
}
