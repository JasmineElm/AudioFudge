from typing import Any, Dict


CONFIG: Dict[str, Any] = {
    "title": "Time Slice",
    "description": "Ported effect from sample code.",
    "module": "time_slice",
    "func": "time_slice_main",
    "params": [
        {"name": "window_size", "type": "int", "default": 512, "help": "Window Size"}
    ],
}
