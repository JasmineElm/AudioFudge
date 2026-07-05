from typing import Any, Dict


CONFIG: Dict[str, Any] = {
    "title": "Temporal Gravity Warp",
    "description": "Ported effect from sample code.",
    "module": "temporal_gravity_warp",
    "func": "temporal_gravity_warp",
    "params": [
        {
            "name": "gravity_factor",
            "type": "float",
            "default": 2.0,
            "help": "Gravity Factor",
        },
        {"name": "wet_mix", "type": "float", "default": 0.5, "help": "Wet Mix"},
    ],
}
