CONFIG = {
    "title": "silence",
    "description": "Trims leading and trailing silent parts.",
    "func": "sox_silence",
    "params": [
        {
            "name": "threshold",
            "type": "float",
            "default": -50.0,
            "param_map": "threshold_db",
            "help": "Silence threshold in dB",
        },
        {
            "name": "silence_sec",
            "type": "float",
            "default": 0.1,
            "help": "Analysis frame size in seconds",
        },
    ],
}
