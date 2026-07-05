CONFIG = {
    "title": "Dynamics Compander",
    "description": "Time-domain compressor, expander, and gate with soft-knee.",
    "func": "compand",
    "params": [
        {
            "name": "ratio",
            "type": "float",
            "default": 1.0,
            "help": "Compression ratio",
        },
        {
            "name": "threshold",
            "type": "float",
            "default": -40.0,
            "param_map": "threshold_db",
            "help": "Threshold level (dB)",
        },
        {
            "name": "attack",
            "type": "float",
            "default": 20.0,
            "param_map": "attack_ms",
            "help": "Attack time (ms)",
        },
        {
            "name": "release",
            "type": "float",
            "default": 500.0,
            "param_map": "release_ms",
            "help": "Release time (ms)",
        },
        {
            "name": "knee",
            "type": "float",
            "default": 0.0,
            "help": "Soft knee width",
        },
        {
            "name": "makeup",
            "type": "float",
            "default": 0.0,
            "param_map": "makeup_db",
            "help": "Makeup gain (dB)",
        },
        {
            "name": "detect",
            "type": "choice",
            "choices": ["peak", "rms"],
            "default": "peak",
            "help": "Detection mode",
        },
    ],
}
