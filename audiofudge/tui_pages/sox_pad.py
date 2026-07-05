CONFIG = {
    "title": "pad",
    "description": "Prepends and appends silent samples.",
    "func": "sox_pad",
    "params": [
        {
            "name": "start",
            "type": "float",
            "default": 0.0,
            "param_map": "start_sec",
            "help": "Silence duration to prepend (sec)",
        },
        {
            "name": "end",
            "type": "float",
            "default": 0.0,
            "param_map": "end_sec",
            "help": "Silence duration to append (sec)",
        },
    ],
}
