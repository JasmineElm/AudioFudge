CONFIG = {
    "title": "Amplitude",
    "description": "Boosts or reduces audio volume in decibels (dB), with optional peak normalization.",
    "func": "amplitude",
    "params": [
        {
            "name": "gain",
            "type": "envelope",
            "default": 0.0,
            "param_map": "gain_db",
            "help": "Volume gain adjustment in dB (float or shape:val envelope)",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Normalize peak amplitude to 0dB",
        },
        {
            "name": "loudness",
            "type": "bool",
            "default": False,
            "help": "Apply ISO 226 equal-loudness curve matching the gain change",
        },
        {
            "name": "ref_level",
            "type": "float",
            "default": 65.0,
            "param_map": "reference_level",
            "help": "Equal loudness reference level in phons",
        },
    ],
}
