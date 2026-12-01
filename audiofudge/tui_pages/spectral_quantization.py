from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Spectral Quantization",
    "description": "Ported effect from sample code.",
    "module": "spectral_quantization",
    "func": "quantize_spectrum_stft",
    "params": [
        {"name": "num_buckets", "type": "int", "default": 20, "help": "Num Buckets"},
        {
            "name": "frame_length",
            "type": "int",
            "default": 2048,
            "help": "Frame Length",
        },
        {"name": "hop_length", "type": "int", "default": 512, "help": "Hop Length"},
    ],
}
