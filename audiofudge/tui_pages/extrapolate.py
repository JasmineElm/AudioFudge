CONFIG = {
    "title": "Extrapolate",
    "description": "Extrapolate high frequencies from lower frequencies using LPC.",
    "func": "extrapolate",
    "params": [
        {
            "name": "lo_freq",
            "type": "float",
            "default": 0.0,
            "help": "Lower bound of source band",
        },
        {
            "name": "hi_freq",
            "type": "float",
            "default": 440.0,
            "help": "Upper bound of source band",
        },
    ],
}
