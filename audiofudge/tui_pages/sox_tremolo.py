CONFIG = {
    "title": "tremolo",
    "description": "LFO-driven amplitude modulation.",
    "func": "sox_tremolo",
    "params": [
        {
            "name": "speed",
            "type": "envelope",
            "default": 5.0,
            "help": "LFO frequency in Hz",
        },
        {
            "name": "depth",
            "type": "envelope",
            "default": 40.0,
            "help": "Modulation depth percent (0 to 100)",
        },
    ],
}
