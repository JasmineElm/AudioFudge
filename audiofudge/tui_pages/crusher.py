from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Crusher",
    "description": "Sample and hold bitcrusher.",
    "func": "crusher",
    "params": [
        {
            "name": "normfreq",
            "type": "float",
            "default": 0.1,
            "min": 0.0001,
            "max": 1.0,
            "help": "Normalized frequency of the sample and hold (0.0 to 1.0)",
        },
        {
            "name": "bits",
            "type": "float",
            "default": 8.0,
            "min": 1.0,
            "max": 32.0,
            "help": "Bit depth to quantize to",
        },
    ],
}
