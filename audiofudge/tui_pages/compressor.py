CONFIG = {
    "title": "Compressor",
    "description": "Dynamic range feedforward compressor with soft/hard knee curves, threshold, ratio, attack, release, and makeup gain.",
    "func": "compressor",
    "params": [
        {
            "name": "threshold",
            "type": "float",
            "default": -20.0,
            "help": "Threshold level in dB (-60.0 – 0.0)",
        },
        {
            "name": "ratio",
            "type": "float",
            "default": 4.0,
            "help": "Compression slope ratio (1.0 – 20.0)",
        },
        {
            "name": "attack_ms",
            "type": "float",
            "default": 20.0,
            "help": "Attack time in milliseconds",
        },
        {
            "name": "release_ms",
            "type": "float",
            "default": 100.0,
            "help": "Release time in milliseconds",
        },
        {
            "name": "knee_width",
            "type": "float",
            "default": 6.0,
            "help": "Soft-knee compression range in dB",
        },
        {
            "name": "makeup",
            "type": "float",
            "default": 0.0,
            "param_map": "makeup_gain",
            "help": "Makeup gain boost in dB",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output",
        },
    ],
}
