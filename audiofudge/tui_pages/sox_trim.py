CONFIG = {
    "title": "trim",
    "description": "Crops audio to start time and duration.",
    "func": "sox_trim",
    "params": [
        {
            "name": "start",
            "type": "float",
            "default": 0.0,
            "param_map": "start_time",
            "help": "Trim start time in seconds",
        },
        {
            "name": "duration",
            "type": "float",
            "default": 0.0,
            "help": "Trim duration in seconds (0.0 for end of file)",
        },
    ],
}
