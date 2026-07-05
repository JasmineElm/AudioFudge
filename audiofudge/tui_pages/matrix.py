CONFIG = {
    "title": "MS Matrix Mixer",
    "description": "Encodes L/R to Mid/Side or decodes M/S to Left/Right.",
    "func": "matrix_mixer",
    "params": [
        {
            "name": "direction",
            "type": "choice",
            "choices": ["lr2ms", "ms2lr"],
            "default": "lr2ms",
            "help": "Conversion direction",
        },
        {
            "name": "mid_gain",
            "type": "float",
            "default": 0.0,
            "param_map": "mid_gain_db",
            "help": "Mid channel gain (dB)",
        },
        {
            "name": "side_gain",
            "type": "float",
            "default": 0.0,
            "param_map": "side_gain_db",
            "help": "Side channel gain (dB)",
        },
    ],
}
