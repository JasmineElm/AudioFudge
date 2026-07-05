from typing import Any, Dict


CONFIG: Dict[str, Any] = {
    "title": "Melt Spectrum",
    "description": "Ported effect from sample code.",
    "module": "melt_spectrum",
    "func": "melt_spectrum_main",
    "params": [
        {"name": "slice_size", "type": "int", "default": 250, "help": "Slice Size"}
    ],
}
