CONFIG = {
    "title": "Paulstretch",
    "description": "Extreme sound time stretcher using randomized phase overlap-add.",
    "func": "paulstretch",
    "params": [
        {
            "name": "stretch",
            "type": "float",
            "default": 8.0,
            "help": "Time stretch factor",
        },
        {
            "name": "window_size",
            "type": "float",
            "default": 0.25,
            "param_map": "window_size_seconds",
            "help": "Window size in seconds",
        },
    ],
}
