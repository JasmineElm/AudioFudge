from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Lofi",
    "description": "Ported effect from sample code.",
    "module": "lofi",
    "func": "lofi",
    "params": [
        {
            "name": "drive",
            "type": "envelope",
            "default": 5.0,
            "help": "Overdrive gain factor",
        },
        {
            "name": "quantize_q",
            "type": "envelope",
            "default": 0.3,
            "help": "Quantization step size",
        },
        {
            "name": "reduced_sample_rate",
            "type": "int",
            "default": 8000,
            "help": "Temporary sample rate",
        },
        {
            "name": "kbps_rate",
            "type": "int",
            "default": 64,
            "help": "Simulated bitrate",
        },
        {
            "name": "mp3_iterations",
            "type": "int",
            "default": 1,
            "help": "MP3 encode/decode cycles",
        },
    ],
}
