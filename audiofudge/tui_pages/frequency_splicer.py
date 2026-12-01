from __future__ import annotations

from typing import Any

CONFIG: dict[str, Any] = {
    "title": "Frequency Splicer",
    "description": "Ported effect from sample code.",
    "module": "frequency_splicer",
    "func": "create_morphed_signal",
    "params": [
        {
            "name": "interval_type",
            "type": "str",
            "default": "octave",
            "help": "Interval Type",
        },
        {"name": "base_freq", "type": "int", "default": 100, "help": "Base Freq"},
    ],
}
