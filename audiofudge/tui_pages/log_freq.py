CONFIG = {
    "title": "LogFreq",
    "description": "Map frequencies logarithmically.",
    "func": "log_freq",
    "params": [
        {
            "name": "lo_freq",
            "type": "float",
            "default": 32.0,
            "help": "Lower frequency bound in Hz",
        },
        {
            "name": "hi_freq",
            "type": "float",
            "default": 18000.0,
            "help": "Upper frequency bound in Hz",
        },
        {
            "name": "rand_phase",
            "type": "bool",
            "default": False,
            "help": "Randomize phase for a smeared texture",
        },
    ],
}
