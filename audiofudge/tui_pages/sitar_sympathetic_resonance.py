from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Sitar Sympathetic Resonance",
    "description": "Ported effect from sample code.",
    "module": "sitar_sympathetic_resonance",
    "func": "sitar_sympathetic_resonance",
    "params": [
        {
            "name": "resonant_freqs",
            "type": "float",
            "default": None,
            "help": "Resonant Freqs",
        },
        {"name": "decay", "type": "float", "default": 1.0, "help": "Decay"},
        {"name": "wet_mix", "type": "float", "default": 0.5, "help": "Wet Mix"},
        {"name": "threshold", "type": "float", "default": 12.0, "help": "Threshold"},
    ],
}
