CONFIG = {
    "title": "fade",
    "description": "Applies a fade-in and/or fade-out curve.",
    "func": "sox_fade",
    "params": [
        {
            "name": "fade_in",
            "type": "float",
            "default": 0.0,
            "param_map": "fade_in_sec",
            "help": "Fade-in duration in seconds",
        },
        {
            "name": "fade_out",
            "type": "float",
            "default": 0.0,
            "param_map": "fade_out_sec",
            "help": "Fade-out duration in seconds",
        },
        {
            "name": "fade_type",
            "type": "choice",
            "choices": ["linear", "cosine"],
            "default": "linear",
            "help": "Fade curve type",
        },
    ],
}
