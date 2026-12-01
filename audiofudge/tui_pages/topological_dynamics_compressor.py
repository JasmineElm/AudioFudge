from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Topological Dynamics Compressor",
    "description": "Ported effect from sample code.",
    "module": "topological_dynamics_compressor",
    "func": "topological_compressor",
    "params": [
        {"name": "threshold", "type": "int", "default": -20, "help": "Threshold"},
        {"name": "ratio", "type": "float", "default": 4.0, "help": "Ratio"},
        {
            "name": "persistence_scale",
            "type": "float",
            "default": 0.1,
            "help": "Persistence Scale",
        },
    ],
}
