from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Spectral Flow Compressor",
    "description": "Ported effect from sample code.",
    "module": "spectral_flow_compressor",
    "func": "spectral_flow_compressor",
    "params": [
        {"name": "threshold", "type": "int", "default": -20, "help": "Threshold"},
        {"name": "ratio", "type": "float", "default": 4.0, "help": "Ratio"},
        {"name": "viscosity", "type": "float", "default": 0.1, "help": "Viscosity"},
        {"name": "window_size", "type": "int", "default": 1024, "help": "Window Size"},
        {"name": "hop_size", "type": "int", "default": 256, "help": "Hop Size"},
    ],
}
