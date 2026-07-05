CONFIG = {
    "title": "CDP Stretch",
    "description": "Stretches the audio in the time domain using granular synthesis.",
    "func": "cdp_stretch",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["time"],
            "default": "time",
            "help": "Stretch mode",
        },
        {
            "name": "stretch_factor",
            "type": "float",
            "default": 2.0,
            "help": "Time stretch multiplier",
        },
        {
            "name": "grain_size_ms",
            "type": "float",
            "default": 50.0,
            "help": "Grain size in ms",
        },
    ],
}
