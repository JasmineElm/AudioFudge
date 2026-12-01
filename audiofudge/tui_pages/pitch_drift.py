from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Pitch Drift",
    "description": "Ported effect from sample code.",
    "module": "pitch_drift",
    "func": "pitch_drift",
    "params": [
        {"name": "drift_depth", "type": "float", "default": 0.1, "help": "Drift Depth"},
        {"name": "drift_rate", "type": "float", "default": 0.05, "help": "Drift Rate"},
    ],
}
