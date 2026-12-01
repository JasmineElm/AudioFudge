from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Variable Quantizer",
    "description": "Ported effect from sample code.",
    "module": "variable_quantizer",
    "func": "variable_quantizer",
    "params": [
        {"name": "frame_size", "type": "int", "default": 2048, "help": "Frame Size"},
        {"name": "hop_size", "type": "int", "default": 512, "help": "Hop Size"},
        {
            "name": "min_quant_bits",
            "type": "int",
            "default": 4,
            "help": "Min Quant Bits",
        },
        {
            "name": "max_quant_bits",
            "type": "int",
            "default": 16,
            "help": "Max Quant Bits",
        },
    ],
}
