from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Fractional Calculus Compressor",
    "description": "Ported effect from sample code.",
    "module": "fractional_calculus_compressor",
    "func": "fractional_compressor",
    "params": [
        {
            "name": "threshold",
            "type": "envelope",
            "default": -20.0,
            "help": "dB threshold",
        },
        {
            "name": "ratio",
            "type": "envelope",
            "default": 4.0,
            "help": "Compression ratio",
        },
        {
            "name": "alpha",
            "type": "float",
            "default": 0.5,
            "help": "Fractional derivative order (0 to 1)",
        },
        {
            "name": "attack",
            "type": "float",
            "default": 0.01,
            "help": "Attack time in seconds",
        },
        {
            "name": "release",
            "type": "float",
            "default": 0.1,
            "help": "Release time in seconds",
        },
        {
            "name": "glow",
            "type": "envelope",
            "default": 1.0,
            "help": "Intensity of the ringing effect",
        },
    ],
}
