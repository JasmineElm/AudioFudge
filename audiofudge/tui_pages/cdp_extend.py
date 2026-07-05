CONFIG = {
    "title": "CDP Extend",
    "description": "Extends the duration of a sound by iterating or zigzagging grains.",
    "func": "cdp_extend",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["iterate", "zigzag"],
            "default": "iterate",
            "help": "Extension mode",
        },
        {
            "name": "factor",
            "type": "float",
            "default": 2.0,
            "help": "Time extension factor",
        },
        {
            "name": "grain_size_ms",
            "type": "float",
            "default": 50.0,
            "help": "Grain size in ms",
        },
    ],
}
