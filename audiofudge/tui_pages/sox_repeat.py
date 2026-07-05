CONFIG = {
    "title": "repeat",
    "description": "Loops the entire audio file multiple times.",
    "func": "sox_repeat",
    "params": [
        {
            "name": "count",
            "type": "float",
            "default": 1.0,
            "help": "Number of times to repeat",
        }
    ],
}
