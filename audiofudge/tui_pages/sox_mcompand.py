CONFIG = {
    "title": "mcompand",
    "description": "3-band multiband compander.",
    "func": "sox_mcompand",
    "params": [
        {
            "name": "crossover1",
            "type": "float",
            "default": 150.0,
            "help": "Low-to-mid crossover in Hz",
        },
        {
            "name": "crossover2",
            "type": "float",
            "default": 3000.0,
            "help": "Mid-to-high crossover in Hz",
        },
        {
            "name": "low_ratio",
            "type": "float",
            "default": 1.0,
            "help": "Low band ratio",
        },
        {
            "name": "low_thresh",
            "type": "float",
            "default": -40.0,
            "help": "Low band threshold in dB",
        },
        {
            "name": "mid_ratio",
            "type": "float",
            "default": 1.0,
            "help": "Mid band ratio",
        },
        {
            "name": "mid_thresh",
            "type": "float",
            "default": -40.0,
            "help": "Mid band threshold in dB",
        },
        {
            "name": "high_ratio",
            "type": "float",
            "default": 1.0,
            "help": "High band ratio",
        },
        {
            "name": "high_thresh",
            "type": "float",
            "default": -40.0,
            "help": "High band threshold in dB",
        },
    ],
}
