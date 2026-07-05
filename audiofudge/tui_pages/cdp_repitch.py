CONFIG = {
    "title": "CDP Repitch",
    "description": "Repitches the audio by analyzing zero-crossing wavesets and resampling them.",
    "func": "cdp_repitch",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["quantize"],
            "default": "quantize",
            "help": "Repitch mode",
        },
        {
            "name": "target_hz",
            "type": "float",
            "default": 261.63,
            "help": "Target frequency in Hz",
        },
    ],
}
