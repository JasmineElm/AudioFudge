CONFIG = {
    "title": "Shrink",
    "description": "Scale the frequency spectrum (pitch shift without phase vocoder).",
    "func": "shrink",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["shrink", "expand"],
            "default": "shrink",
            "help": "Scaling mode",
        },
        {
            "name": "factor",
            "type": "choice",
            "choices": ["2", "4", "8", "16"],
            "default": "2",
            "help": "Scaling factor",
        },
    ],
}
