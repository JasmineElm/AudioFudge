CONFIG = {
    "title": "dcshift",
    "description": "Applies a DC offset shift with an optional limiter.",
    "func": "sox_dcshift",
    "params": [
        {
            "name": "shift",
            "type": "float",
            "default": 0.0,
            "help": "DC shift offset (-1.0 to 1.0)",
        },
        {
            "name": "limiter_gain",
            "type": "float",
            "default": 0.0,
            "help": "Limiter gain (0.0 for no limiter)",
        },
    ],
}
